declare module 'passport-jwt' {
  export type JwtFromRequestFunction = (...args: unknown[]) => string | null;

  export interface StrategyOptions {
    readonly jwtFromRequest: JwtFromRequestFunction;
    readonly secretOrKey: string | Buffer;
    readonly ignoreExpiration?: boolean;
  }

  export class Strategy {
    constructor(options: StrategyOptions);
  }

  export const ExtractJwt: {
    fromAuthHeaderAsBearerToken(): JwtFromRequestFunction;
  };
}
