import { IsString, IsNotEmpty, IsObject, IsOptional, ValidateNested } from 'class-validator';
import { Type } from 'class-transformer';

export class InputDataDto {
  @IsString()
  @IsNotEmpty()
  type: string;

  @IsString()
  @IsOptional()
  content?: string;

  @IsString()
  @IsOptional()
  format?: string;

  @IsObject()
  @IsOptional()
  metadata?: Record<string, any>;
}

export class AIRequestDto {
  @IsString()
  @IsNotEmpty()
  task: string;

  @IsNotEmpty()
  input: string | InputDataDto | InputDataDto[];

  @IsObject()
  @IsOptional()
  options?: Record<string, any>;
}
