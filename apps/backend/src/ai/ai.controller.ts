import { Body, Controller, Get, Param, Post } from '@nestjs/common';
import { AIService } from './ai.service';
import { AIRequestDto } from './dto/ai-request.dto';

@Controller('v1/ai')
export class AIController {
  constructor(private readonly aiService: AIService) {}

  @Post('process')
  async process(@Body() request: AIRequestDto) {
    return this.aiService.processRequest(request);
  }

  @Get('status/:requestId')
  async getStatus(@Param('requestId') requestId: string) {
    return this.aiService.getTaskStatus(requestId);
  }
}
