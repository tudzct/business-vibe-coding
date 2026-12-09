import {
  Column,
  Entity,
  PrimaryColumn,
  PrimaryGeneratedColumn,
} from 'typeorm';

export enum SessionKind {
  LIVE_STREAM = 'LIVE_STREAM',
  VIDEO_CONFERENCE = 'VIDEO_CONFERENCE',
}

export enum SessionStatus {
  LOBBY = 'LOBBY',
  LIVE = 'LIVE',
  ENDED = 'ENDED',
}

export enum ParticipantRole {
  HOST = 'HOST',
  BROADCASTER = 'BROADCASTER',
  VIEWER = 'VIEWER',
  STAGE_PARTICIPANT = 'STAGE_PARTICIPANT',
}

export enum ParticipantStatus {
  JOINED = 'JOINED',
  LEFT = 'LEFT',
}

export enum LayoutMode {
  EQUAL_PROMINENCE = 'EQUAL_PROMINENCE',
  SIDEBAR = 'SIDEBAR',
  PRESENTER = 'PRESENTER',
}

export enum StageRequestStatus {
  PENDING = 'PENDING',
  ACCEPTED = 'ACCEPTED',
  REJECTED = 'REJECTED',
  CANCELLED = 'CANCELLED',
}

export enum StreamStatus {
  READY = 'READY',
  STARTING = 'STARTING',
  LIVE = 'LIVE',
  ENDED = 'ENDED',
}

export enum RecordingStatus {
  IDLE = 'IDLE',
  STARTING = 'STARTING',
  RECORDING = 'RECORDING',
  STOPPED = 'STOPPED',
  FAILED = 'FAILED',
}

export enum ShareKind {
  SCREEN = 'SCREEN',
  PDF = 'PDF',
}

export enum ShareStatus {
  ACTIVE = 'ACTIVE',
  STOPPED = 'STOPPED',
}

@Entity({ name: 'principals' })
export class PrincipalEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ name: 'user_id', type: 'varchar', length: 191 })
  userId!: string;
}

@Entity({ name: 'virtual_backgrounds' })
export class VirtualBackgroundEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ type: 'varchar', length: 2048, name: 'asset_reference' })
  assetReference!: string;

  @Column({ type: 'boolean', default: true })
  active!: boolean;
}

@Entity({ name: 'sessions' })
export class SessionEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ type: 'enum', enum: SessionKind })
  kind!: SessionKind;

  @Column({ type: 'enum', enum: SessionStatus, default: SessionStatus.LOBBY })
  status!: SessionStatus;

  @Column({ name: 'designated_host_principal_id', type: 'char', length: 36, collation: 'ascii_bin' })
  designatedHostPrincipalId!: string;

  @Column({ name: 'host_participant_id', type: 'char', length: 36, collation: 'ascii_bin', nullable: true })
  hostParticipantId!: string | null;

  @Column({ name: 'version', type: 'int', unsigned: true, default: 0 })
  version!: number;
}

@Entity({ name: 'participants' })
export class ParticipantEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ name: 'session_id', type: 'char', length: 36, collation: 'ascii_bin' })
  sessionId!: string;

  @Column({ name: 'principal_id', type: 'char', length: 36, collation: 'ascii_bin' })
  principalId!: string;

  @Column({ name: 'user_id', type: 'varchar', length: 191 })
  userId!: string;

  @Column({ name: 'display_name', type: 'varchar', length: 50 })
  displayName!: string;

  @Column({ type: 'enum', enum: ParticipantRole })
  role!: ParticipantRole;

  @Column({ type: 'enum', enum: ParticipantStatus, default: ParticipantStatus.JOINED })
  status!: ParticipantStatus;

  @Column({ name: 'joined_at', type: 'datetime', precision: 3 })
  joinedAt!: Date;

  @Column({ name: 'left_at', type: 'datetime', precision: 3, nullable: true })
  leftAt!: Date | null;

  @Column({ name: 'microphone_enabled', type: 'boolean', default: false })
  microphoneEnabled!: boolean;

  @Column({ name: 'camera_enabled', type: 'boolean', default: false })
  cameraEnabled!: boolean;

  @Column({ type: 'int', unsigned: true, default: 1 })
  version!: number;
}

@Entity({ name: 'media_preferences' })
export class MediaPreferenceEntity {
  @PrimaryColumn({ name: 'participant_id', type: 'char', length: 36, collation: 'ascii_bin' })
  participantId!: string;

  @Column({ name: 'microphone_device_id', type: 'varchar', length: 255, nullable: true })
  microphoneDeviceId!: string | null;

  @Column({ name: 'camera_device_id', type: 'varchar', length: 255, nullable: true })
  cameraDeviceId!: string | null;

  @Column({ name: 'speaker_device_id', type: 'varchar', length: 255, nullable: true })
  speakerDeviceId!: string | null;

  @Column({ name: 'virtual_background_id', type: 'char', length: 36, collation: 'ascii_bin', nullable: true })
  virtualBackgroundId!: string | null;

  @Column({ name: 'updated_at', type: 'datetime', precision: 3 })
  updatedAt!: Date;
}

@Entity({ name: 'view_preferences' })
export class ViewPreferenceEntity {
  @PrimaryColumn({ name: 'participant_id', type: 'char', length: 36, collation: 'ascii_bin' })
  participantId!: string;

  @Column({ type: 'enum', enum: LayoutMode, default: LayoutMode.EQUAL_PROMINENCE })
  layout!: LayoutMode;

  @Column({ name: 'focused_participant_id', type: 'char', length: 36, collation: 'ascii_bin', nullable: true })
  focusedParticipantId!: string | null;

  @Column({ name: 'side_panel', type: 'varchar', length: 64, nullable: true })
  sidePanel!: string | null;

  @Column({ name: 'picture_in_picture', type: 'boolean', default: false })
  pictureInPicture!: boolean;

  @Column({ name: 'updated_at', type: 'datetime', precision: 3 })
  updatedAt!: Date;
}

@Entity({ name: 'live_streams' })
export class LiveStreamEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ name: 'session_id', type: 'char', length: 36, collation: 'ascii_bin' })
  sessionId!: string;

  @Column({ type: 'enum', enum: StreamStatus, default: StreamStatus.READY })
  status!: StreamStatus;

  @Column({ type: 'int', unsigned: true, default: 0 })
  version!: number;

  @Column({ name: 'started_at', type: 'datetime', precision: 3, nullable: true })
  startedAt!: Date | null;

  @Column({ name: 'ended_at', type: 'datetime', precision: 3, nullable: true })
  endedAt!: Date | null;
}

@Entity({ name: 'stage_requests' })
export class StageRequestEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ name: 'session_id', type: 'char', length: 36, collation: 'ascii_bin' })
  sessionId!: string;

  @Column({ name: 'participant_id', type: 'char', length: 36, collation: 'ascii_bin' })
  participantId!: string;

  @Column({ type: 'enum', enum: StageRequestStatus, default: StageRequestStatus.PENDING })
  status!: StageRequestStatus;

  @Column({ name: 'created_at', type: 'datetime', precision: 3 })
  createdAt!: Date;
}

@Entity({ name: 'reaction_events' })
export class ReactionEventEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ name: 'session_id', type: 'char', length: 36, collation: 'ascii_bin' })
  sessionId!: string;

  @Column({ name: 'participant_id', type: 'char', length: 36, collation: 'ascii_bin' })
  participantId!: string;

  @Column({ type: 'varchar', length: 20 })
  reaction!: string;

  @Column({ name: 'created_at', type: 'datetime', precision: 3 })
  createdAt!: Date;

  @Column({ type: 'bigint', unsigned: true })
  sequence!: string;
}

@Entity({ name: 'recordings' })
export class RecordingEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ name: 'session_id', type: 'char', length: 36, collation: 'ascii_bin' })
  sessionId!: string;

  @Column({ type: 'enum', enum: RecordingStatus })
  status!: RecordingStatus;
}

@Entity({ name: 'content_shares' })
export class ContentShareEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ name: 'session_id', type: 'char', length: 36, collation: 'ascii_bin' })
  sessionId!: string;

  @Column({ type: 'enum', enum: ShareKind })
  kind!: ShareKind;

  @Column({ type: 'enum', enum: ShareStatus })
  status!: ShareStatus;

  @Column({ name: 'source_reference', type: 'varchar', length: 2048 })
  sourceReference!: string;
}

@Entity({ name: 'idempotency_responses' })
export class IdempotencyResponseEntity {
  @PrimaryColumn({ type: 'char', length: 36, collation: 'ascii_bin' })
  id!: string;

  @Column({ name: 'status_code', type: 'smallint', unsigned: true })
  statusCode!: number;

  @Column({ name: 'response_body', type: 'json' })
  responseBody!: Record<string, unknown>;
}

@Entity({ name: 'idempotency_records' })
export class IdempotencyRecordEntity {
  @PrimaryGeneratedColumn({ type: 'bigint', unsigned: true })
  id!: string;

  @Column({ name: 'principal_id', type: 'char', length: 36, collation: 'ascii_bin' })
  principalId!: string;

  @Column({ name: 'session_id', type: 'char', length: 36, collation: 'ascii_bin' })
  sessionId!: string;

  @Column({ type: 'varchar', length: 100 })
  operation!: string;

  @Column({ name: 'idempotency_key', type: 'varchar', length: 191 })
  idempotencyKey!: string;

  @Column({ name: 'payload_hash', type: 'char', length: 64, collation: 'ascii_bin' })
  payloadHash!: string;

  @Column({ name: 'response_reference', type: 'char', length: 36, collation: 'ascii_bin' })
  responseReference!: string;

  @Column({ name: 'completed_at', type: 'datetime', precision: 3 })
  completedAt!: Date;

  @Column({ name: 'expires_at', type: 'datetime', precision: 3 })
  expiresAt!: Date;
}
