import {
  Body,
  Controller,
  Get,
  Post,
  Req,
  Res,
  UseGuards,
} from '@nestjs/common';
import { AuthService } from './auth.service';
import { LoginDto } from './dto/login.dto';
import { type Request, type Response } from 'express';
import { RegisterDto } from './dto/register.dto';
import { UserDetails } from './decorators/user-details.dercorator';
import { type AuthenticatedUser } from './types/authenticated-user';
import { AuthGuard } from './guards/auth.guard';

@Controller('v1/auth')
export class AuthController {
  constructor(private readonly authService: AuthService) {}

  @Post('login')
  public async login(
    @Body() loginDto: LoginDto,
    @Res({ passthrough: true }) response: Response,
  ) {
    return this.authService.login(loginDto, response);
  }

  @Post('register')
  public async register(
    @Body() registerDto: RegisterDto,
    @Res({ passthrough: true }) response: Response,
  ) {
    return this.authService.register(registerDto, response);
  }

  @Post('logout')
  public async logout(
    @Req() request: Request,
    @Res({ passthrough: true }) response: Response,
  ) {
    return this.authService.logout(request, response);
  }

  @Get('me')
  @UseGuards(AuthGuard)
  public getMe(@UserDetails() authenticatedUser: AuthenticatedUser) {
    return this.authService.getMe(authenticatedUser);
  }
}
