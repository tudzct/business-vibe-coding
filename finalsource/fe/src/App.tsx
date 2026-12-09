import { useEffect, useMemo, useRef, useState } from 'react';
import {
  getJoinErrorMessage,
  joinSession,
  resolveSessionJoinContext,
  type JoinedParticipant,
  type JoinSessionPayload,
  type SessionJoinContext,
  type SessionSummary,
} from './sessionApi';
import { PreviewService, type ParticipantRole, type PreviewPermissionState } from './previewService';

type Device = 'camera' | 'microphone';

const initialMedia: PreviewPermissionState = {
  cameraPermission: 'UNKNOWN',
  microphonePermission: 'UNKNOWN',
  cameraAvailable: false,
  microphoneAvailable: false,
  cameraEnabled: false,
  microphoneEnabled: false,
};

function MediaIcon({ device, muted }: { device: Device; muted: boolean }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 24 24" className="media-icon">
      {device === 'camera' ? (
        <>
          <rect x="3" y="6" width="13" height="12" rx="2" />
          <path d="m16 10 5-3v10l-5-3z" />
        </>
      ) : (
        <>
          <rect x="9" y="3" width="6" height="12" rx="3" />
          <path d="M5 11v1a7 7 0 0 0 14 0v-1M12 19v3m-4 0h8" />
        </>
      )}
      {muted && <path d="m4 4 16 16" className="icon-slash" />}
    </svg>
  );
}

function initialsFor(name: string): string {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? '')
    .join('');
}

function JoinedSession({
  participant,
  session,
  stream,
}: {
  participant: JoinedParticipant;
  session: SessionSummary;
  stream: MediaStream | null;
}) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const hasLiveVideoTrack = participant.cameraEnabled && Boolean(stream?.getVideoTracks().some((track) => track.readyState === 'live'));

  useEffect(() => {
    if (videoRef.current) {
      videoRef.current.srcObject = stream;
    }
  }, [stream]);

  const count = session.participantCount;
  return (
    <main className="joined-page">
      <section className="joined-session" aria-label="Joined session">
        <div className="brand-mark" aria-hidden="true"><span /><span /><span /></div>
        <header className="intro-copy joined-intro">
          <h1>Session joined</h1>
          <p>{session.kind === 'LIVE_STREAM' ? 'You are now watching the live session' : 'You are now in the video conference'}</p>
        </header>
        <div className="session-status-row">
          <span className="live-chip"><span className="live-dot" />{session.status}</span>
          {count !== undefined && <span className="first-join-chip session-count">{count} in session</span>}
        </div>
        <div className="joined-video-tile">
          {hasLiveVideoTrack ? (
            <video ref={videoRef} autoPlay muted playsInline aria-label={`${participant.displayName} camera`} />
          ) : (
            <div className="avatar-fallback" aria-label={`${participant.displayName} participant tile`}>
              {initialsFor(participant.displayName)}
            </div>
          )}
          <span className="joined-name">{participant.displayName}</span>
          <span className="tile-mic-indicator" aria-hidden="true"><MediaIcon device="microphone" muted={!participant.microphoneEnabled} /></span>
        </div>
      </section>
    </main>
  );
}

export default function App() {
  const [displayName, setDisplayName] = useState('');
  const [role] = useState<ParticipantRole>('HOST');
  const [media, setMedia] = useState(initialMedia);
  const [pending, setPending] = useState<Device | null>(null);
  const [deniedDevice, setDeniedDevice] = useState<Device | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [joining, setJoining] = useState(false);
  const [fieldError, setFieldError] = useState('');
  const [joinError, setJoinError] = useState('');
  const [joined, setJoined] = useState<{ participant: JoinedParticipant; session: SessionSummary } | null>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const participantKey = useRef(crypto.randomUUID()).current;
  const idempotencyKeyRef = useRef<string | null>(null);
  const payloadSignatureRef = useRef('');
  const sessionContext = useMemo<SessionJoinContext | null>(() => resolveSessionJoinContext(), []);
  const preview = useMemo(() => PreviewService.prepare({
    participantKey,
    role,
    displayName,
    requestCamera: media.cameraEnabled,
    requestMicrophone: media.microphoneEnabled,
  }, media), [displayName, media, participantKey, role]);

  useEffect(() => {
    streamRef.current = stream;
    if (videoRef.current) videoRef.current.srcObject = stream;
  }, [stream]);

  useEffect(() => () => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
  }, []);

  const updateDevice = (
    device: Device,
    permission: 'UNKNOWN' | 'GRANTED' | 'DENIED',
    available: boolean,
    enabled: boolean,
  ) => {
    setMedia((current) => device === 'camera'
      ? { ...current, cameraPermission: permission, cameraAvailable: available, cameraEnabled: enabled }
      : { ...current, microphonePermission: permission, microphoneAvailable: available, microphoneEnabled: enabled });
  };

  const requestDevice = async (device: Device) => {
    if (pending || role === 'VIEWER') return;
    setPending(device);
    setDeniedDevice(null);
    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        updateDevice(device, 'UNKNOWN', false, false);
        setDeniedDevice(device);
        return;
      }
      const next = await navigator.mediaDevices.getUserMedia({ audio: device === 'microphone', video: device === 'camera' });
      const kind = device === 'camera' ? 'video' : 'audio';
      const activeTracks = streamRef.current?.getTracks() ?? [];
      const retainedTracks = activeTracks.filter((track) => track.kind !== kind && track.readyState === 'live');
      activeTracks.filter((track) => track.kind === kind).forEach((track) => track.stop());
      setStream(new MediaStream([...retainedTracks, ...next.getTracks()]));
      updateDevice(device, 'GRANTED', true, true);
    } catch (error) {
      const denied = error instanceof DOMException && ['NotAllowedError', 'PermissionDeniedError'].includes(error.name);
      updateDevice(device, denied ? 'DENIED' : 'UNKNOWN', false, false);
      setDeniedDevice(device);
    } finally {
      setPending(null);
    }
  };

  const toggleDevice = (device: Device) => {
    const enabled = device === 'camera' ? media.cameraEnabled : media.microphoneEnabled;
    if (!enabled) {
      void requestDevice(device);
      return;
    }
    stream?.getTracks()
      .filter((track) => track.kind === (device === 'camera' ? 'video' : 'audio'))
      .forEach((track) => track.stop());
    updateDevice(device, 'GRANTED', true, false);
  };

  const handleJoin = async () => {
    const trimmedName = displayName.trim();
    if (trimmedName.length === 0 || trimmedName.length > 50) {
      setFieldError('Enter a display name from 1 to 50 characters.');
      return;
    }
    setFieldError('');
    setJoinError('');
    if (!sessionContext) {
      setJoinError('The session context is unavailable. Open the session link again and retry.');
      return;
    }

    const payload: JoinSessionPayload = {
      displayName: trimmedName,
      microphoneEnabled: preview.microphoneEnabled,
      cameraEnabled: preview.cameraEnabled,
      microphoneDeviceId: null,
      cameraDeviceId: null,
      speakerDeviceId: null,
      virtualBackgroundId: null,
    };
    const signature = JSON.stringify(payload);
    if (signature !== payloadSignatureRef.current || !idempotencyKeyRef.current) {
      idempotencyKeyRef.current = crypto.randomUUID();
      payloadSignatureRef.current = signature;
    }

    setJoining(true);
    try {
      const response = await joinSession(sessionContext, payload, idempotencyKeyRef.current);
      setJoined({ participant: response.data.participant, session: response.data.session });
    } catch (error) {
      setJoinError(getJoinErrorMessage(error));
    } finally {
      setJoining(false);
    }
  };

  if (joined) {
    return <JoinedSession participant={joined.participant} session={joined.session} stream={stream} />;
  }

  const cameraEnabled = preview.cameraEnabled;
  const microphoneEnabled = preview.microphoneEnabled;
  const primaryActionLabel = role === 'HOST' || role === 'BROADCASTER' ? 'Go Live' : 'Join Now';

  return (
    <main className="prejoin-page">
      <section className="prejoin-card" aria-label="Pre-join preview">
        <div className="brand-mark" aria-hidden="true"><span /><span /><span /></div>
        <header className="intro-copy"><h1>Get Started</h1><p>Setup your audio and video before joining</p></header>
        <div className="first-join-chip">You are the first to join</div>
        <section className="preview-area" aria-label="Audio and video preview">
          <div className="video-tile">
            <video ref={videoRef} className={cameraEnabled ? '' : 'is-hidden'} autoPlay muted playsInline aria-label="Camera preview" />
            {!cameraEnabled && <div className="avatar-fallback" aria-hidden="true">{displayName.trim() ? initialsFor(displayName) : <span className="avatar-person" />}</div>}
            <span className="tile-mic-indicator" aria-hidden="true"><MediaIcon device="microphone" muted={!microphoneEnabled} /></span>
          </div>
          <div className="preview-controls">
            <div className="media-controls">
              {(['camera', 'microphone'] as const).map((device) => {
                const enabled = device === 'camera' ? cameraEnabled : microphoneEnabled;
                return <div className="media-control-wrap" key={device}>
                  <button className={`media-control ${enabled ? 'is-enabled' : ''}`} type="button" onClick={() => toggleDevice(device)} disabled={pending !== null || role === 'VIEWER'} aria-label={`${enabled ? 'Turn' : 'Turn'} ${device} ${enabled ? 'off' : 'on'}`} aria-pressed={enabled}>
                    {pending === device ? <span className="control-spinner" aria-label={`Requesting ${device} access`} /> : <MediaIcon device={device} muted={!enabled} />}
                  </button>
                  <button className="control-overflow" type="button" aria-label="Open device menu" aria-expanded={menuOpen} onClick={() => setMenuOpen((open) => !open)}><span /><span /><span /></button>
                  {device === 'camera' && menuOpen && <div className="static-device-menu" aria-hidden="true"><span /><span /></div>}
                </div>;
              })}
              <button className="decorative-control" type="button" aria-label="Additional preview control"><span className="speaker-glyph" /></button>
            </div>
            <button className="settings-control" type="button" aria-label="Preview settings"><span className="settings-glyph" /></button>
          </div>
          <div className="name-and-action">
            <label className="name-input-wrap">
              <span className="visually-hidden">Display name</span>
              <input value={displayName} onChange={(event) => { setDisplayName(event.target.value); setFieldError(''); }} placeholder="Enter name" maxLength={50} autoComplete="name" aria-invalid={fieldError.length > 0} aria-describedby={fieldError ? 'display-name-error' : undefined} />
              {fieldError && <span id="display-name-error" className="field-error">{fieldError}</span>}
            </label>
            <button className={`join-button ${joining ? 'is-loading' : ''}`} type="button" disabled={!preview.isReadyToJoin || joining} onClick={() => void handleJoin()}>
              {joining && <span className="button-spinner" aria-label="Joining session" />}
              <span>{primaryActionLabel}</span>
            </button>
          </div>
          {joinError && <p className="join-error" role="alert">{joinError}</p>}
        </section>
      </section>
      {joining && (role === 'HOST' || role === 'BROADCASTER') && <div className="loading-scrim" role="status" aria-live="polite"><div className="loading-unit"><span className="loading-spinner" /><span>Going live...</span></div></div>}
      {deniedDevice && <div className="dialog-scrim"><section className="permission-dialog" role="dialog" aria-modal="true" aria-labelledby="permission-title" aria-describedby="permission-description">
        <button className="dialog-close" type="button" aria-label="Dismiss permission dialog" onClick={() => setDeniedDevice(null)}>×</button>
        <div className="dialog-icon" aria-hidden="true"><span /></div>
        <h2 id="permission-title">Allow to use your microphone and camera</h2>
        <p id="permission-description">Access to Microphone and Camera is required. Enable permissions for Microphone and Camera by clicking “Allow” on the pop-up.</p>
        <div className="dialog-actions"><button className="dismiss-button" type="button" onClick={() => setDeniedDevice(null)}>Dismiss</button><button className="retry-button" type="button" onClick={() => void requestDevice(deniedDevice)}>Retry</button></div>
      </section></div>}
    </main>
  );
}
