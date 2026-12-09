import { Injectable, UnauthorizedException } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { PassportStrategy } from '@nestjs/passport';
import { ExtractJwt, Strategy } from 'passport-jwt';

export interface SessionAccessTokenPayload {
  readonly principalId: string;
  readonly sessionId: string;
  readonly userId: string;
}

@Injectable()
export class SessionAccessTokenStrategy extends PassportStrategy(Strategy) {
  constructor(configService: ConfigService) {
    const secret = configService.get<string>('JWT_SECRET');
    if (!secret) {
      throw new Error('JWT_SECRET must be configured');
    }

    super({
      jwtFromRequest: ExtractJwt.fromAuthHeaderAsBearerToken(),
      secretOrKey: secret,
      ignoreExpiration: false,
    });
  }

  validate(payload: Partial<SessionAccessTokenPayload>): SessionAccessTokenPayload {
    if (
      typeof payload.principalId !== 'string' ||
      typeof payload.sessionId !== 'string' ||
      typeof payload.userId !== 'string' ||
      payload.principalId.trim().length === 0 ||
      payload.sessionId.trim().length === 0 ||
      payload.userId.trim().length === 0
    ) {
      throw new UnauthorizedException('The authentication context is invalid');
    }

    return {
      principalId: payload.principalId,
      sessionId: payload.sessionId,
      userId: payload.userId,
    };
  }
}
