import { IsBoolean, IsOptional, IsString, IsUUID } from 'class-validator';

export class JoinSessionDto {
  @IsString()
  readonly displayName!: string;

  @IsBoolean()
  readonly microphoneEnabled!: boolean;

  @IsBoolean()
  readonly cameraEnabled!: boolean;

  @IsOptional()
  @IsString()
  readonly microphoneDeviceId!: string | null;

  @IsOptional()
  @IsString()
  readonly cameraDeviceId!: string | null;

  @IsOptional()
  @IsString()
  readonly speakerDeviceId!: string | null;

  @IsOptional()
  @IsUUID('4')
  readonly virtualBackgroundId!: string | null;
}
