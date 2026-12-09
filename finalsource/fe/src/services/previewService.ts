export type ParticipantRole =
  | 'HOST'
  | 'BROADCASTER'
  | 'VIEWER'
  | 'STAGE_PARTICIPANT';

export type PermissionStatus = 'UNKNOWN' | 'GRANTED' | 'DENIED';

export interface PreviewCommand {
  participantKey: string;
  role: ParticipantRole;
  displayName: string;
  requestCamera: boolean;
  requestMicrophone: boolean;
}

export interface PreviewState {
  participantKey: string;
  cameraPermission: PermissionStatus;
  microphonePermission: PermissionStatus;
  cameraAvailable: boolean;
  microphoneAvailable: boolean;
  cameraEnabled: boolean;
  microphoneEnabled: boolean;
  isReadyToJoin: boolean;
}

interface DeviceStreams {
  camera?: MediaStream;
  microphone?: MediaStream;
}

const states = new Map<string, PreviewState>();
const streams = new Map<string, DeviceStreams>();

function stopTracks(stream: MediaStream | undefined): void {
  stream?.getTracks().forEach((track) => track.stop());
}

function errorIsPermissionDenied(error: unknown): boolean {
  return (
    error instanceof DOMException &&
    (error.name === 'NotAllowedError' || error.name === 'SecurityError')
  );
}

async function requestCamera(
  participantKey: string,
  devices: DeviceStreams,
): Promise<{ permission: PermissionStatus; available: boolean }> {
  if (!navigator.mediaDevices?.getUserMedia) {
    return { permission: 'UNKNOWN', available: false };
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: true,
    });
    stopTracks(devices.camera);
    devices.camera = stream;
    streams.set(participantKey, devices);
    return {
      permission: 'GRANTED',
      available: stream.getVideoTracks().length > 0,
    };
  } catch (error) {
    return {
      permission: errorIsPermissionDenied(error) ? 'DENIED' : 'UNKNOWN',
      available: false,
    };
  }
}

async function requestMicrophone(
  participantKey: string,
  devices: DeviceStreams,
): Promise<{ permission: PermissionStatus; available: boolean }> {
  if (!navigator.mediaDevices?.getUserMedia) {
    return { permission: 'UNKNOWN', available: false };
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: true,
      video: false,
    });
    stopTracks(devices.microphone);
    devices.microphone = stream;
    streams.set(participantKey, devices);
    return {
      permission: 'GRANTED',
      available: stream.getAudioTracks().length > 0,
    };
  } catch (error) {
    return {
      permission: errorIsPermissionDenied(error) ? 'DENIED' : 'UNKNOWN',
      available: false,
    };
  }
}

export const PreviewService = {
  async prepare(command: PreviewCommand): Promise<PreviewState> {
    const previous = states.get(command.participantKey);
    const devices = streams.get(command.participantKey) ?? {};

    let cameraPermission = previous?.cameraPermission ?? 'UNKNOWN';
    let microphonePermission = previous?.microphonePermission ?? 'UNKNOWN';
    let cameraAvailable = previous?.cameraAvailable ?? false;
    let microphoneAvailable = previous?.microphoneAvailable ?? false;
    let cameraEnabled = false;
    let microphoneEnabled = false;

    if (command.role === 'VIEWER') {
      stopTracks(devices.camera);
      stopTracks(devices.microphone);
      delete devices.camera;
      delete devices.microphone;
      streams.delete(command.participantKey);
    } else {
      if (command.requestCamera) {
        const result = await requestCamera(command.participantKey, devices);
        cameraPermission = result.permission;
        cameraAvailable = result.available;
        cameraEnabled = result.permission === 'GRANTED' && result.available;
      } else {
        stopTracks(devices.camera);
        delete devices.camera;
        if (streams.has(command.participantKey)) streams.set(command.participantKey, devices);
      }

      if (command.requestMicrophone) {
        const result = await requestMicrophone(command.participantKey, devices);
        microphonePermission = result.permission;
        microphoneAvailable = result.available;
        microphoneEnabled = result.permission === 'GRANTED' && result.available;
      } else {
        stopTracks(devices.microphone);
        delete devices.microphone;
        if (streams.has(command.participantKey)) streams.set(command.participantKey, devices);
      }
    }

    const isReadyToJoin =
      command.displayName != null &&
      command.displayName.trim().length > 0 &&
      command.displayName.trim().length <= 50;

    const next: PreviewState = {
      participantKey: command.participantKey,
      cameraPermission,
      microphonePermission,
      cameraAvailable,
      microphoneAvailable,
      cameraEnabled,
      microphoneEnabled,
      isReadyToJoin,
    };
    states.set(command.participantKey, next);
    return next;
  },

  getStream(participantKey: string): MediaStream | null {
    const devices = streams.get(participantKey);
    const tracks = [
      ...(devices?.camera?.getVideoTracks() ?? []),
      ...(devices?.microphone?.getAudioTracks() ?? []),
    ];
    return tracks.length > 0 ? new MediaStream(tracks) : null;
  },

  release(participantKey: string): void {
    const devices = streams.get(participantKey);
    stopTracks(devices?.camera);
    stopTracks(devices?.microphone);
    streams.delete(participantKey);
    states.delete(participantKey);
  },
};
