export type ParticipantRole = 'HOST' | 'BROADCASTER' | 'VIEWER' | 'STAGE_PARTICIPANT';
export type PermissionStatus = 'UNKNOWN' | 'GRANTED' | 'DENIED';

export interface PreviewCommand {
  participantKey: string;
  role: ParticipantRole;
  displayName: string | null;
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

export interface PreviewPermissionState extends Omit<PreviewState, 'participantKey' | 'isReadyToJoin'> {}

export const PreviewService = {
  prepare(command: PreviewCommand, media: PreviewPermissionState): PreviewState {
    const name = command.displayName?.trim() ?? '';
    const viewer = command.role === 'VIEWER';
    return {
      participantKey: command.participantKey,
      cameraPermission: media.cameraPermission,
      microphonePermission: media.microphonePermission,
      cameraAvailable: media.cameraAvailable,
      microphoneAvailable: media.microphoneAvailable,
      cameraEnabled: !viewer && command.requestCamera && media.cameraAvailable && media.cameraPermission === 'GRANTED' && media.cameraEnabled,
      microphoneEnabled: !viewer && command.requestMicrophone && media.microphoneAvailable && media.microphonePermission === 'GRANTED' && media.microphoneEnabled,
      isReadyToJoin: name.length > 0 && name.length <= 50,
    };
  },
};
