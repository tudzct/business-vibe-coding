import {
  Body,
  Controller,
  Get,
  Headers,
  Param,
  ParseUUIDPipe,
  Post,
  Query,
  Req,
  UseGuards,
} from '@nestjs/common';
import { AuthGuard } from '@nestjs/passport';
import type { Request } from 'express';
import { JoinSessionDto } from './session-join.dto';
import { SessionJoinService } from './session-join.service';
import type { SessionAccessTokenPayload } from './session-access-token.strategy';

type AuthenticatedRequest = Request & { user: SessionAccessTokenPayload };

@Controller('api/v1/sessions/:sessionId')
@UseGuards(AuthGuard('jwt'))
export class SessionJoinController {
  constructor(private readonly sessionJoinService: SessionJoinService) {}

  @Post('participants')
  async join(
    @Param('sessionId', new ParseUUIDPipe({ version: '4' })) sessionId: string,
    @Headers('idempotency-key') idempotencyKey: string | undefined,
    @Body() dto: JoinSessionDto,
    @Req() request: AuthenticatedRequest,
  ) {
    return this.sessionJoinService.join(sessionId, dto, request.user, idempotencyKey);
  }

  @Get('state')
  async state(
    @Param('sessionId', new ParseUUIDPipe({ version: '4' })) sessionId: string,
    @Query('reactionCursor') reactionCursor: string | undefined,
    @Req() request: AuthenticatedRequest,
  ) {
    return this.sessionJoinService.getState(sessionId, request.user, reactionCursor);
  }
}
