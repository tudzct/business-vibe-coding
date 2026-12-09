import { useEffect, useRef, useState } from 'react';
import { figmaSvgAssets } from './assets/figmaSvgAssets';
import {
  PreviewService,
  type ParticipantRole,
  type PreviewCommand,
  type PreviewState,
} from './services/previewService';

const assetHashes = {
  avatar: '400a1f7d4a9b0787f8b50bd78027a6024dc03b86a6ad980ff69a2d340df11802',
  microphone: '591f8722672322912908cb0a203a44ca7ffedd46d293e6cbdc70ad50287ccc1e',
  mutedMicrophone: '6aa424b5b720b133023e17e2e11eda695c1779f2b65bb6dd0b330864139c34dd',
  camera: '753ed54d3a72771e822cbc34b89a2c8915091d85266fd17a551706133277c555',
  mutedCamera: '288f6ee80531db0176f08a709317b3dd8e3ed994536f4783411ed8575b0b466a',
  more: 'e259dcc54fdbbbf8a01d9d95fb9ea16ba5f256d1471e85a4b6f27ef3a82e9976',
  settings: '40e5dd91ff850a7e8bd1c4bcaa4e8e516b316964475bf9284b5577d825fd133c',
  broadcast: 'b423c9a08eb3278c93c5ece396585cf4caceca8980a043aaff96ed6bd8439b74',
  join: 'af1aa7538688cdddfc6f090328ec8b145118cd05fe8949dbfda7bf95116ff5cf',
  selected: 'fcec2c46cb540b63a5e2c8217980edcf7a389bb81b4bdc60a0b4a1bd40927445',
} as const;

const sampleMicrophones = [
  'Default - MacBook Pro Microphone (Built-in)',
  'MacBook Pro Microphone (Built-in)',
  'Bose Microphone',
];

const allowedRoles: ParticipantRole[] = [
  'HOST',
  'BROADCASTER',
  'VIEWER',
  'STAGE_PARTICIPANT',
];

function toSvgDataUri(hash: string): string {
  const svg = figmaSvgAssets[hash];
  return svg ? `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}` : '';
}

function SvgAsset({ hash, className = '' }: { hash: string; className?: string }) {
  return (
    <img
      className={className}
      src={toSvgDataUri(hash)}
      alt=""
      aria-hidden="true"
    />
  );
}

function resolveRole(value: string | null): ParticipantRole {
  return value && allowedRoles.includes(value as ParticipantRole)
    ? (value as ParticipantRole)
    : 'BROADCASTER';
}

function initialsFor(name: string): string {
  return name
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? '')
    .join('');
}

function displayNameIsReady(displayName: string | null | undefined): boolean {
  return (
    displayName != null &&
    displayName.trim().length > 0 &&
    displayName.trim().length <= 50
  );
}

export default function App() {
  const [command, setCommand] = useState<PreviewCommand>(() => {
    const query = new URLSearchParams(window.location.search);
    return {
      participantKey: query.get('participantKey')?.trim() ?? '',
      role: resolveRole(query.get('role')),
      displayName: '',
      requestCamera: false,
      requestMicrophone: false,
    };
  });
  const [previewState, setPreviewState] = useState<PreviewState | null>(null);
  const [permissionDialogOpen, setPermissionDialogOpen] = useState(false);
  const [retryRequest, setRetryRequest] = useState<{
    camera: boolean;
    microphone: boolean;
  } | null>(null);
  const [pending, setPending] = useState(false);
  const [microphoneMenuOpen, setMicrophoneMenuOpen] = useState(false);
  const [selectedMicrophone, setSelectedMicrophone] = useState(sampleMicrophones[0]);
  const videoRef = useRef<HTMLVideoElement>(null);

  useEffect(() => {
    if (command.participantKey) return;

    let participantKey = '';
    try {
      participantKey = window.sessionStorage.getItem('uc01.participantKey')?.trim() ?? '';
    } catch {
      participantKey = '';
    }
    if (!participantKey) {
      participantKey = window.crypto.randomUUID();
      try {
        window.sessionStorage.setItem('uc01.participantKey', participantKey);
      } catch {
        // Keep the generated key for this mounted page when session storage is unavailable.
      }
    }
    setCommand((current) => ({ ...current, participantKey }));
  }, [command.participantKey]);

  useEffect(() => {
    const video = videoRef.current;
    if (!video || !command.participantKey) return;
    video.srcObject = PreviewService.getStream(command.participantKey);
    return () => {
      video.srcObject = null;
    };
  }, [command.participantKey, previewState]);

  useEffect(
    () => () => {
      if (command.participantKey) PreviewService.release(command.participantKey);
    },
    [command.participantKey],
  );

  const cameraEnabled = previewState?.cameraEnabled ?? false;
  const microphoneEnabled = previewState?.microphoneEnabled ?? false;
  const isReadyToJoin =
    previewState?.isReadyToJoin ?? displayNameIsReady(command.displayName);
  const roleAction =
    command.role === 'HOST' || command.role === 'BROADCASTER' ? 'Go Live' : 'Join Now';

  async function preparePreview(nextCommand: PreviewCommand): Promise<void> {
    if (!nextCommand.participantKey || pending) return;
    const preparedCommand =
      nextCommand.role === 'VIEWER'
        ? { ...nextCommand, requestCamera: false, requestMicrophone: false }
        : nextCommand;
    setPending(true);
    setCommand(preparedCommand);
    try {
      const nextState = await PreviewService.prepare(preparedCommand);
      setPreviewState(nextState);
      const cameraFailed =
        preparedCommand.requestCamera &&
        (nextState.cameraPermission !== 'GRANTED' || !nextState.cameraAvailable);
      const microphoneFailed =
        preparedCommand.requestMicrophone &&
        (nextState.microphonePermission !== 'GRANTED' || !nextState.microphoneAvailable);
      setPermissionDialogOpen(cameraFailed || microphoneFailed);
      if (cameraFailed || microphoneFailed) {
        setRetryRequest({ camera: cameraFailed, microphone: microphoneFailed });
        setCommand((current) => ({
          ...current,
          requestCamera: cameraFailed ? false : current.requestCamera,
          requestMicrophone: microphoneFailed ? false : current.requestMicrophone,
        }));
      } else {
        setRetryRequest(null);
      }
    } finally {
      setPending(false);
    }
  }

  function toggleDevice(device: 'camera' | 'microphone'): void {
    if (command.role === 'VIEWER') return;
    const nextCommand = {
      ...command,
      requestCamera:
        device === 'camera' ? !command.requestCamera : command.requestCamera,
      requestMicrophone:
        device === 'microphone' ? !command.requestMicrophone : command.requestMicrophone,
    };
    void preparePreview(nextCommand);
  }

  const displayInitials = initialsFor(command.displayName);

  return (
    <main className="prejoin-page">
      <section className="prejoin-shell" aria-label="Pre-join preview">
        <div className="logo-row" aria-hidden="true">
          <span className="brand-mark">
            <i />
            <i />
            <i />
          </span>
        </div>

        <header className="intro-copy">
          <h1>Get Started</h1>
          <p>Setup your audio and video before joining</p>
        </header>

        <div className="status-chip">You are the first to join</div>

        <div className={`preview-stack${microphoneMenuOpen ? ' menu-visible' : ''}`}>
          <div className="video-tile">
            <video
              ref={videoRef}
              className={cameraEnabled ? 'camera-feed is-visible' : 'camera-feed'}
              autoPlay
              muted
              playsInline
              aria-label="Camera preview"
            />
            {!cameraEnabled && (
              <div className="avatar-placeholder" aria-label="Camera preview unavailable">
                {displayInitials ? (
                  <span>{displayInitials}</span>
                ) : (
                  <SvgAsset hash={assetHashes.avatar} className="avatar-icon" />
                )}
              </div>
            )}
            <span className="tile-microphone" aria-label={microphoneEnabled ? 'Microphone on' : 'Microphone muted'}>
              <SvgAsset
                hash={microphoneEnabled ? assetHashes.microphone : assetHashes.mutedMicrophone}
                className="tile-mic-icon"
              />
            </span>
          </div>

          <div className="media-row" aria-label="Audio and video controls">
            <div className="device-control microphone-control">
              <button
                className={`device-toggle${microphoneEnabled ? ' is-enabled' : ''}`}
                type="button"
                onClick={() => toggleDevice('microphone')}
                disabled={pending || !command.participantKey || command.role === 'VIEWER'}
                aria-label={microphoneEnabled ? 'Mute microphone' : 'Enable microphone'}
                aria-pressed={microphoneEnabled}
                aria-busy={pending}
              >
                {pending && command.requestMicrophone ? (
                  <span className="busy-spinner" aria-hidden="true" />
                ) : (
                  <SvgAsset
                    hash={microphoneEnabled ? assetHashes.microphone : assetHashes.mutedMicrophone}
                    className="control-icon"
                  />
                )}
              </button>
              <span className="device-divider" aria-hidden="true" />
              <button
                className="more-button"
                type="button"
                onClick={() => setMicrophoneMenuOpen((open) => !open)}
                disabled={pending}
                aria-label="Choose microphone"
                aria-expanded={microphoneMenuOpen}
                aria-controls="microphone-menu"
              >
                <SvgAsset hash={assetHashes.more} className="more-icon" />
              </button>
              {microphoneMenuOpen && (
                <div className="device-menu" id="microphone-menu" role="listbox" aria-label="Microphone devices">
                  {sampleMicrophones.map((microphone) => (
                    <button
                      className={`device-option${selectedMicrophone === microphone ? ' is-selected' : ''}`}
                      key={microphone}
                      type="button"
                      role="option"
                      aria-selected={selectedMicrophone === microphone}
                      onClick={() => {
                        setSelectedMicrophone(microphone);
                        setMicrophoneMenuOpen(false);
                      }}
                    >
                      <span>{microphone}</span>
                      {selectedMicrophone === microphone && (
                        <SvgAsset hash={assetHashes.selected} className="selected-icon" />
                      )}
                    </button>
                  ))}
                </div>
              )}
            </div>

            <div className="device-control camera-control">
              <button
                className={`device-toggle${cameraEnabled ? ' is-enabled' : ''}`}
                type="button"
                onClick={() => toggleDevice('camera')}
                disabled={pending || !command.participantKey || command.role === 'VIEWER'}
                aria-label={cameraEnabled ? 'Turn camera off' : 'Turn camera on'}
                aria-pressed={cameraEnabled}
                aria-busy={pending}
              >
                {pending && command.requestCamera ? (
                  <span className="busy-spinner" aria-hidden="true" />
                ) : (
                  <SvgAsset
                    hash={cameraEnabled ? assetHashes.camera : assetHashes.mutedCamera}
                    className="control-icon"
                  />
                )}
              </button>
              <span className="device-divider" aria-hidden="true" />
              <button className="more-button" type="button" disabled aria-label="Camera options">
                <SvgAsset hash={assetHashes.more} className="more-icon" />
              </button>
            </div>

            <button className="icon-button disabled-design-control" type="button" disabled aria-label="Screen sharing">
              <SvgAsset hash={assetHashes.camera} className="small-control-icon" />
            </button>
            <button className="icon-button disabled-design-control" type="button" disabled aria-label="Preview settings">
              <SvgAsset hash={assetHashes.settings} className="small-control-icon" />
            </button>
          </div>

          <div className="name-action-row">
            <label className="name-input-wrap">
              <span className="visually-hidden">Display name</span>
              <input
                value={command.displayName}
                onChange={(event) => {
                  const displayName = event.target.value;
                  setCommand((current) => ({ ...current, displayName }));
                  setPreviewState((current) =>
                    current
                      ? { ...current, isReadyToJoin: displayNameIsReady(displayName) }
                      : current,
                  );
                }}
                placeholder="Enter name"
                autoComplete="name"
              />
            </label>
            <button
              className="primary-action"
              type="button"
              onClick={() => void preparePreview(command)}
              disabled={pending || !command.participantKey || !isReadyToJoin}
              aria-busy={pending}
            >
              {pending ? <span className="busy-spinner" aria-hidden="true" /> : null}
              <SvgAsset
                hash={command.role === 'HOST' || command.role === 'BROADCASTER' ? assetHashes.broadcast : assetHashes.join}
                className="action-icon"
              />
              <span>{roleAction}</span>
            </button>
          </div>
        </div>
      </section>

      {permissionDialogOpen && (
        <div className="permission-scrim">
          <section
            className="permission-dialog"
            role="dialog"
            aria-modal="true"
            aria-labelledby="permission-heading"
            aria-describedby="permission-description"
          >
            <div className="permission-copy">
              <h2 id="permission-heading">Allow to use your microphone and camera</h2>
              <p id="permission-description">
                Access to Microphone and Camera is required. Enable permissions for Microphone and Camera by clicking “Allow” on the pop-up.
              </p>
            </div>
            <div className="permission-actions">
              <button
                className="dismiss-action"
                type="button"
                onClick={() => {
                  setPermissionDialogOpen(false);
                  setRetryRequest(null);
                  setCommand((current) => ({
                    ...current,
                    requestCamera: cameraEnabled,
                    requestMicrophone: microphoneEnabled,
                  }));
                }}
              >
                Dismiss
              </button>
              <button
                className="retry-action"
                type="button"
                onClick={() => {
                  if (!retryRequest) return;
                  void preparePreview({
                    ...command,
                    requestCamera: retryRequest.camera || command.requestCamera,
                    requestMicrophone: retryRequest.microphone || command.requestMicrophone,
                  });
                }}
                disabled={pending || !retryRequest}
                aria-busy={pending}
              >
                {pending ? <span className="busy-spinner" aria-hidden="true" /> : null}
                Retry
              </button>
            </div>
          </section>
        </div>
      )}
    </main>
  );
}
