import {
  ConflictException,
  ForbiddenException,
  Injectable,
  NotFoundException,
  UnprocessableEntityException,
  UnauthorizedException,
} from '@nestjs/common';
import { createHash, randomUUID } from 'node:crypto';
import { DataSource } from 'typeorm';
import { JoinSessionDto } from './session-join.dto';
import {
  ContentShareEntity,
  IdempotencyRecordEntity,
  IdempotencyResponseEntity,
  LayoutMode,
  LiveStreamEntity,
  MediaPreferenceEntity,
  ParticipantEntity,
  ParticipantRole,
  ParticipantStatus,
  PrincipalEntity,
  ReactionEventEntity,
  RecordingEntity,
  SessionEntity,
  SessionKind,
  SessionStatus,
  ShareStatus,
  StageRequestEntity,
  VirtualBackgroundEntity,
  ViewPreferenceEntity,
} from './session.entity';
import type { SessionAccessTokenPayload } from './session-access-token.strategy';

const JOIN_OPERATION = 'SESSION_JOIN';

export interface JoinSessionResponse {
  readonly success: true;
  readonly message: string;
  readonly data: {
    readonly participant: Record<string, unknown>;
    readonly session: Record<string, unknown>;
    readonly stream: Record<string, unknown> | null;
    readonly media: Record<string, unknown>;
    readonly view: Record<string, unknown>;
  };
}

export interface SessionStateResponse {
  readonly success: true;
  readonly message: string;
  readonly data: {
    readonly session: Record<string, unknown>;
    readonly selfParticipant: Record<string, unknown>;
    readonly stream: Record<string, unknown> | null;
    readonly recording: Record<string, unknown> | null;
    readonly share: Record<string, unknown> | null;
    readonly media: Record<string, unknown>;
    readonly view: Record<string, unknown>;
    readonly stageRequests: Record<string, unknown>[];
    readonly reactions: Record<string, unknown>[];
    readonly nextReactionCursor: string;
  };
}

@Injectable()
export class SessionJoinService {
  constructor(private readonly dataSource: DataSource) {}

  async join(
    sessionId: string,
    dto: JoinSessionDto,
    token: SessionAccessTokenPayload,
    idempotencyKey: string | undefined,
  ): Promise<JoinSessionResponse> {
    const normalizedName = dto.displayName.trim();
    const normalizedKey = idempotencyKey?.trim() ?? '';
    if (normalizedName.length === 0 || normalizedName.length > 50) {
      throw new UnprocessableEntityException('The display name must contain 1 to 50 characters');
    }
    if (normalizedKey.length === 0) {
      throw new UnprocessableEntityException('The Idempotency-Key header is required');
    }
    this.assertTrustedContext(sessionId, token);

    const normalizedCommand = {
      sessionId,
      principalId: token.principalId,
      userId: token.userId,
      displayName: normalizedName,
      microphoneEnabled: dto.microphoneEnabled,
      cameraEnabled: dto.cameraEnabled,
      microphoneDeviceId: dto.microphoneDeviceId ?? null,
      cameraDeviceId: dto.cameraDeviceId ?? null,
      speakerDeviceId: dto.speakerDeviceId ?? null,
      virtualBackgroundId: dto.virtualBackgroundId ?? null,
    };
    const payloadHash = createHash('sha256')
      .update(JSON.stringify(normalizedCommand))
      .digest('hex');

    return this.dataSource.transaction('SERIALIZABLE', async (manager) => {
      const principal = await manager.findOne(PrincipalEntity, {
        where: { id: token.principalId },
      });
      if (!principal || principal.userId !== token.userId) {
        throw new UnauthorizedException('The authentication context is invalid');
      }

      const session = await manager.findOne(SessionEntity, {
        where: { id: sessionId },
        lock: { mode: 'pessimistic_write' },
      });
      if (!session) {
        throw new NotFoundException('The requested session is unavailable');
      }

      const now = new Date();
      const existing = await manager.findOne(IdempotencyRecordEntity, {
        where: {
          principalId: token.principalId,
          sessionId,
          operation: JOIN_OPERATION,
          idempotencyKey: normalizedKey,
        },
      });
      if (existing && existing.expiresAt > now) {
        if (existing.payloadHash !== payloadHash) {
          throw new ConflictException('The idempotency key was used with a different command');
        }
        const stored = await manager.findOne(IdempotencyResponseEntity, {
          where: { id: existing.responseReference },
        });
        if (!stored) {
          throw new ConflictException('The previous command response is unavailable');
        }
        return stored.responseBody as unknown as JoinSessionResponse;
      }
      if (existing) {
        await manager.remove(existing);
      }

      if (session.status === SessionStatus.ENDED) {
        throw new ConflictException('The session cannot be joined');
      }

      const joinedCount = await manager.count(ParticipantEntity, {
        where: { sessionId, status: ParticipantStatus.JOINED },
      });
      const capacity = session.kind === SessionKind.VIDEO_CONFERENCE ? 100 : 1000;
      if (joinedCount >= capacity) {
        throw new ConflictException('The session is at capacity');
      }

      if (session.kind === SessionKind.LIVE_STREAM) {
        const nonViewerCount = await manager
          .createQueryBuilder(ParticipantEntity, 'participant')
          .where('participant.session_id = :sessionId', { sessionId })
          .andWhere('participant.status = :status', { status: ParticipantStatus.JOINED })
          .andWhere('participant.role <> :role', { role: ParticipantRole.VIEWER })
          .getCount();
        if (nonViewerCount >= 10 && token.principalId !== session.designatedHostPrincipalId) {
          throw new ConflictException('The session has reached its active-participant capacity');
        }
      }

      const duplicate = await manager.count(ParticipantEntity, {
        where: { sessionId, principalId: token.principalId, status: ParticipantStatus.JOINED },
      });
      if (duplicate > 0) {
        throw new ConflictException('The participant has already joined this session');
      }

      const virtualBackground = normalizedCommand.virtualBackgroundId
        ? await manager.findOne(VirtualBackgroundEntity, {
            where: { id: normalizedCommand.virtualBackgroundId, active: true },
          })
        : null;
      if (normalizedCommand.virtualBackgroundId && !virtualBackground) {
        throw new UnprocessableEntityException('The selected virtual background is unavailable');
      }

      const role = this.resolveRole(session, token.principalId);
      const participant = manager.create(ParticipantEntity, {
        id: randomUUID(),
        sessionId,
        principalId: token.principalId,
        userId: token.userId,
        displayName: normalizedName,
        role,
        status: ParticipantStatus.JOINED,
        joinedAt: now,
        leftAt: null,
        microphoneEnabled: role === ParticipantRole.VIEWER ? false : dto.microphoneEnabled,
        cameraEnabled: role === ParticipantRole.VIEWER ? false : dto.cameraEnabled,
        version: 1,
      });
      await manager.save(participant);

      const media = manager.create(MediaPreferenceEntity, {
        participantId: participant.id,
        microphoneDeviceId: normalizedCommand.microphoneDeviceId,
        cameraDeviceId: normalizedCommand.cameraDeviceId,
        speakerDeviceId: normalizedCommand.speakerDeviceId,
        virtualBackgroundId: normalizedCommand.virtualBackgroundId,
        updatedAt: now,
      });
      const view = manager.create(ViewPreferenceEntity, {
        participantId: participant.id,
        layout: LayoutMode.EQUAL_PROMINENCE,
        focusedParticipantId: null,
        sidePanel: null,
        pictureInPicture: false,
        updatedAt: now,
      });
      await manager.save([media, view]);

      if (role === ParticipantRole.HOST) {
        session.hostParticipantId = participant.id;
        session.status = SessionStatus.LIVE;
      }
      session.version += 1;
      await manager.save(session);

      const stream = await manager.findOne(LiveStreamEntity, { where: { sessionId } });
      const response: JoinSessionResponse = {
        success: true,
        message: 'Session joined successfully',
        data: {
          participant: this.participantResponse(participant),
          session: this.sessionResponse(session, joinedCount + 1),
          stream: stream ? this.streamResponse(stream) : null,
          media: this.mediaResponse(media),
          view: this.viewResponse(view),
        },
      };
      const responseReference = randomUUID();
      const responseEntity = manager.create(IdempotencyResponseEntity, {
        id: responseReference,
        statusCode: 201,
        responseBody: response as unknown as Record<string, unknown>,
      });
      await manager.save(responseEntity);
      await manager.save(
        manager.create(IdempotencyRecordEntity, {
          principalId: token.principalId,
          sessionId,
          operation: JOIN_OPERATION,
          idempotencyKey: normalizedKey,
          payloadHash,
          responseReference,
          completedAt: now,
          expiresAt: new Date(now.getTime() + 24 * 60 * 60 * 1000),
        }),
      );
      return response;
    });
  }

  async getState(
    sessionId: string,
    token: SessionAccessTokenPayload,
    reactionCursor?: string,
  ): Promise<SessionStateResponse> {
    this.assertTrustedContext(sessionId, token);
    const manager = this.dataSource.manager;
    const principal = await manager.findOne(PrincipalEntity, { where: { id: token.principalId } });
    if (!principal || principal.userId !== token.userId) {
      throw new UnauthorizedException('The authentication context is invalid');
    }
    const session = await manager.findOne(SessionEntity, { where: { id: sessionId } });
    if (!session) {
      throw new NotFoundException('The requested session is unavailable');
    }
    const participant = await manager.findOne(ParticipantEntity, {
      where: { sessionId, principalId: token.principalId, status: ParticipantStatus.JOINED },
    });
    if (!participant) {
      throw new ForbiddenException('The participant is not joined to this session');
    }
    const [media, view, stream, recording, share, stageRequests, reactions] = await Promise.all([
      manager.findOne(MediaPreferenceEntity, { where: { participantId: participant.id } }),
      manager.findOne(ViewPreferenceEntity, { where: { participantId: participant.id } }),
      manager.findOne(LiveStreamEntity, { where: { sessionId } }),
      manager.findOne(RecordingEntity, { where: { sessionId } }),
      manager.findOne(ContentShareEntity, { where: { sessionId, status: ShareStatus.ACTIVE } }),
      manager.find(StageRequestEntity, { where: { sessionId }, order: { createdAt: 'ASC' } }),
      manager.find(ReactionEventEntity, { where: { sessionId }, order: { sequence: 'ASC' }, take: 50 }),
    ]);
    if (!media || !view) {
      throw new ConflictException('The participant preferences are unavailable');
    }
    return {
      success: true,
      message: 'Session state loaded successfully',
      data: {
        session: this.sessionResponse(session),
        selfParticipant: this.participantResponse(participant),
        stream: stream ? this.streamResponse(stream) : null,
        recording: recording ? { id: recording.id, sessionId: recording.sessionId, status: recording.status } : null,
        share: share ? { id: share.id, sessionId: share.sessionId, kind: share.kind, status: share.status, sourceReference: share.sourceReference } : null,
        media: this.mediaResponse(media),
        view: this.viewResponse(view),
        stageRequests: stageRequests.map((item) => ({ id: item.id, sessionId: item.sessionId, participantId: item.participantId, status: item.status, createdAt: item.createdAt })),
        reactions: reactions.map((item) => ({ id: item.id, sessionId: item.sessionId, participantId: item.participantId, reaction: item.reaction, createdAt: item.createdAt, sequence: item.sequence })),
        nextReactionCursor: reactionCursor ?? '',
      },
    };
  }

  private assertTrustedContext(sessionId: string, token: SessionAccessTokenPayload): void {
    if (
      token.sessionId !== sessionId ||
      token.principalId.trim().length === 0 ||
      token.userId.trim().length === 0
    ) {
      throw new ForbiddenException('The operation is rejected for the supplied access context');
    }
  }

  private resolveRole(session: SessionEntity, principalId: string): ParticipantRole {
    if (principalId === session.designatedHostPrincipalId) {
      return ParticipantRole.HOST;
    }
    return session.kind === SessionKind.LIVE_STREAM
      ? ParticipantRole.VIEWER
      : ParticipantRole.BROADCASTER;
  }

  private participantResponse(participant: ParticipantEntity): Record<string, unknown> {
    return {
      id: participant.id,
      sessionId: participant.sessionId,
      principalId: participant.principalId,
      userId: participant.userId,
      displayName: participant.displayName,
      role: participant.role,
      status: participant.status,
      joinedAt: participant.joinedAt,
      leftAt: participant.leftAt,
      microphoneEnabled: participant.microphoneEnabled,
      cameraEnabled: participant.cameraEnabled,
      version: participant.version,
    };
  }

  private sessionResponse(session: SessionEntity, participantCount?: number): Record<string, unknown> {
    return {
      id: session.id,
      kind: session.kind,
      status: session.status,
      hostParticipantId: session.hostParticipantId,
      version: session.version,
      ...(participantCount === undefined ? {} : { participantCount }),
    };
  }

  private streamResponse(stream: LiveStreamEntity): Record<string, unknown> {
    return {
      id: stream.id,
      sessionId: stream.sessionId,
      status: stream.status,
      version: stream.version,
      startedAt: stream.startedAt,
      endedAt: stream.endedAt,
    };
  }

  private mediaResponse(media: MediaPreferenceEntity): Record<string, unknown> {
    return {
      participantId: media.participantId,
      microphoneDeviceId: media.microphoneDeviceId,
      cameraDeviceId: media.cameraDeviceId,
      speakerDeviceId: media.speakerDeviceId,
      virtualBackgroundId: media.virtualBackgroundId,
      updatedAt: media.updatedAt,
    };
  }

  private viewResponse(view: ViewPreferenceEntity): Record<string, unknown> {
    return {
      participantId: view.participantId,
      layout: view.layout,
      focusedParticipantId: view.focusedParticipantId,
      sidePanel: view.sidePanel,
      pictureInPicture: view.pictureInPicture,
      updatedAt: view.updatedAt,
    };
  }
}
