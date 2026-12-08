import { useEffect, useMemo, useRef, useState } from 'react';
import { PreviewService, type ParticipantRole, type PreviewPermissionState } from './previewService';

type Device = 'camera' | 'microphone';
const initialMedia: PreviewPermissionState = {
  cameraPermission: 'UNKNOWN', microphonePermission: 'UNKNOWN',
  cameraAvailable: false, microphoneAvailable: false,
  cameraEnabled: false, microphoneEnabled: false,
};

function MediaIcon({ device, muted }: { device: Device; muted: boolean }) {
  return <svg aria-hidden="true" viewBox="0 0 24 24" className="media-icon">
    {device === 'camera' ? <><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3z"/></> : <><rect x="9" y="3" width="6" height="12" rx="3"/><path d="M5 11v1a7 7 0 0 0 14 0v-1M12 19v3m-4 0h8"/></>}
    {muted && <path d="m4 4 16 16" className="icon-slash"/>}
  </svg>;
}

export default function App() {
  const [displayName, setDisplayName] = useState('');
  const [role] = useState<ParticipantRole>('HOST');
  const [media, setMedia] = useState(initialMedia);
  const [pending, setPending] = useState<Device | null>(null);
  const [deniedDevice, setDeniedDevice] = useState<Device | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const [stream, setStream] = useState<MediaStream | null>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const participantKey = useRef(crypto.randomUUID()).current;
  const preview = useMemo(() => PreviewService.prepare({
    participantKey, role, displayName,
    requestCamera: media.cameraEnabled, requestMicrophone: media.microphoneEnabled,
  }, media), [displayName, media, participantKey, role]);

  useEffect(() => {
    streamRef.current = stream;
    if (videoRef.current) videoRef.current.srcObject = stream;
  }, [stream]);
  useEffect(() => () => { streamRef.current?.getTracks().forEach((track) => track.stop()); }, []);

  const updateDevice = (device: Device, permission: 'UNKNOWN' | 'GRANTED' | 'DENIED', available: boolean, enabled: boolean) => {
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
    } finally { setPending(null); }
  };

  const toggleDevice = (device: Device) => {
    const enabled = device === 'camera' ? media.cameraEnabled : media.microphoneEnabled;
    if (!enabled) { void requestDevice(device); return; }
    stream?.getTracks().filter((track) => track.kind === (device === 'camera' ? 'video' : 'audio')).forEach((track) => track.stop());
    updateDevice(device, 'GRANTED', true, false);
  };

  const cameraEnabled = preview.cameraEnabled;
  const microphoneEnabled = preview.microphoneEnabled;

  return <main className="prejoin-page">
    <section className="prejoin-card" aria-label="Pre-join preview">
      <div className="brand-mark" aria-hidden="true"><span/><span/><span/></div>
      <header className="intro-copy"><h1>Get Started</h1><p>Setup your audio and video before joining</p></header>
      <div className="first-join-chip">You are the first to join</div>
      <section className="preview-area" aria-label="Audio and video preview">
        <div className="video-tile">
          <video ref={videoRef} className={cameraEnabled ? '' : 'is-hidden'} autoPlay muted playsInline aria-label="Camera preview"/>
          {!cameraEnabled && <div className="avatar-fallback" aria-hidden="true">{displayName.trim() ? displayName.trim().split(/\s+/).slice(0, 2).map((part) => part[0]?.toUpperCase()).join('') : <span className="avatar-person"/>}</div>}
          <span className="tile-mic-indicator" aria-hidden="true"><MediaIcon device="microphone" muted={!microphoneEnabled}/></span>
        </div>
        <div className="preview-controls">
          <div className="media-controls">
            {(['camera', 'microphone'] as const).map((device) => {
              const enabled = device === 'camera' ? cameraEnabled : microphoneEnabled;
              return <div className="media-control-wrap" key={device}>
                <button className={`media-control ${enabled ? 'is-enabled' : ''}`} type="button" onClick={() => toggleDevice(device)} disabled={pending !== null || role === 'VIEWER'} aria-label={`${enabled ? 'Turn' : 'Turn'} ${device} ${enabled ? 'off' : 'on'}`} aria-pressed={enabled}>
                  {pending === device ? <span className="control-spinner" aria-label={`Requesting ${device} access`}/> : <MediaIcon device={device} muted={!enabled}/>}
                </button>
                <button className="control-overflow" type="button" aria-label="Open device menu" aria-expanded={menuOpen} onClick={() => setMenuOpen((open) => !open)}><span/><span/><span/></button>
                {device === 'camera' && menuOpen && <div className="static-device-menu" aria-hidden="true"><span/><span/></div>}
              </div>;
            })}
            <button className="decorative-control" type="button" aria-label="Additional preview control"><span className="speaker-glyph"/></button>
          </div>
          <button className="settings-control" type="button" aria-label="Preview settings"><span className="settings-glyph"/></button>
        </div>
        <div className="name-and-action">
          <label className="name-input-wrap"><span className="visually-hidden">Display name</span><input value={displayName} onChange={(event) => setDisplayName(event.target.value)} placeholder="Enter name" maxLength={100} autoComplete="name"/></label>
          <button className="join-button" type="button" disabled={!preview.isReadyToJoin}><span className="join-wave" aria-hidden="true">◖</span>Go Live</button>
        </div>
      </section>
    </section>
    {deniedDevice && <div className="dialog-scrim"><section className="permission-dialog" role="dialog" aria-modal="true" aria-labelledby="permission-title" aria-describedby="permission-description">
      <button className="dialog-close" type="button" aria-label="Dismiss permission dialog" onClick={() => setDeniedDevice(null)}>×</button>
      <div className="dialog-icon" aria-hidden="true"><span/></div>
      <h2 id="permission-title">Allow to use your microphone and camera</h2>
      <p id="permission-description">Access to Microphone and Camera is required. Enable permissions for Microphone and Camera by clicking “Allow” on the pop-up.</p>
      <div className="dialog-actions"><button className="dismiss-button" type="button" onClick={() => setDeniedDevice(null)}>Dismiss</button><button className="retry-button" type="button" onClick={() => void requestDevice(deniedDevice)}>Retry</button></div>
    </section></div>}
  </main>;
}
