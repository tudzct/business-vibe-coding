import axios from 'axios';

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? '/api',
});

export interface SessionJoinContext {
  readonly sessionId: string;
  readonly accessToken: string;
}

export interface JoinSessionPayload {
  readonly displayName: string;
  readonly microphoneEnabled: boolean;
  readonly cameraEnabled: boolean;
  readonly microphoneDeviceId: string | null;
  readonly cameraDeviceId: string | null;
  readonly speakerDeviceId: string | null;
  readonly virtualBackgroundId: string | null;
}

export interface JoinedParticipant {
  readonly id: string;
  readonly sessionId: string;
  readonly principalId: string;
  readonly userId: string;
  readonly displayName: string;
  readonly role: string;
  readonly status: string;
  readonly microphoneEnabled: boolean;
  readonly cameraEnabled: boolean;
}

export interface SessionSummary {
  readonly id: string;
  readonly kind: string;
  readonly status: string;
  readonly hostParticipantId: string | null;
  readonly version: number;
  readonly participantCount?: number;
}

export interface JoinSessionResponse {
  readonly success: true;
  readonly message: string;
  readonly data: {
    readonly participant: JoinedParticipant;
    readonly session: SessionSummary;
    readonly stream: Record<string, unknown> | null;
    readonly media: Record<string, unknown>;
    readonly view: Record<string, unknown>;
  };
}

export function resolveSessionJoinContext(): SessionJoinContext | null {
  const sessionId = new URLSearchParams(window.location.search).get('sessionId')?.trim() ?? '';
  const accessToken = window.sessionStorage.getItem('sessionAccessToken')?.trim() ?? '';
  return sessionId.length > 0 && accessToken.length > 0
    ? { sessionId, accessToken }
    : null;
}

export async function joinSession(
  context: SessionJoinContext,
  payload: JoinSessionPayload,
  idempotencyKey: string,
): Promise<JoinSessionResponse> {
  const response = await apiClient.post<JoinSessionResponse>(
    `/v1/sessions/${encodeURIComponent(context.sessionId)}/participants`,
    payload,
    {
      headers: {
        Authorization: `Bearer ${context.accessToken}`,
        'Content-Type': 'application/json',
        'Idempotency-Key': idempotencyKey,
      },
    },
  );
  return response.data;
}

export function getJoinErrorMessage(error: unknown): string {
  if (axios.isAxiosError<{ message?: string }>(error)) {
    const message = error.response?.data?.message;
    if (typeof message === 'string' && message.trim().length > 0) {
      return message;
    }
  }
  return 'The session could not be joined. Review your details and try again.';
}
