import { Module } from '@nestjs/common';
import { DatabaseModule } from './database/database.module';
import { HealthController } from './common/health/health.controller';
import { SessionJoinModule } from './modules/session-join/session-join.module';

@Module({
  imports: [DatabaseModule, SessionJoinModule],
  controllers: [HealthController],
})
export class AppModule {}
