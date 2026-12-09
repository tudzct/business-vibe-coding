import { Module } from '@nestjs/common';
import { PassportModule } from '@nestjs/passport';
import { TypeOrmModule } from '@nestjs/typeorm';
import { SessionJoinController } from './session-join.controller';
import { SessionJoinService } from './session-join.service';
import { SessionAccessTokenStrategy } from './session-access-token.strategy';
import {
  ContentShareEntity,
  IdempotencyRecordEntity,
  IdempotencyResponseEntity,
  LiveStreamEntity,
  MediaPreferenceEntity,
  ParticipantEntity,
  PrincipalEntity,
  ReactionEventEntity,
  RecordingEntity,
  SessionEntity,
  StageRequestEntity,
  ViewPreferenceEntity,
  VirtualBackgroundEntity,
} from './session.entity';

@Module({
  imports: [
    PassportModule.register({ defaultStrategy: 'jwt' }),
    TypeOrmModule.forFeature([
      ContentShareEntity,
      IdempotencyRecordEntity,
      IdempotencyResponseEntity,
      LiveStreamEntity,
      MediaPreferenceEntity,
      ParticipantEntity,
      PrincipalEntity,
      ReactionEventEntity,
      RecordingEntity,
      SessionEntity,
      StageRequestEntity,
      ViewPreferenceEntity,
      VirtualBackgroundEntity,
    ]),
  ],
  controllers: [SessionJoinController],
  providers: [SessionJoinService, SessionAccessTokenStrategy],
})
export class SessionJoinModule {}
