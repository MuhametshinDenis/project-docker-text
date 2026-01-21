import {
  ConflictException,
  Injectable,
  UnauthorizedException,
} from '@nestjs/common';
import { LoginDto } from './dto/login.dto';
import { type Request, type Response } from 'express';
import { UsersService } from '../users/users.service';
import { SessionsManagerService } from '../sessions-manager/sessions-manager.service';
import { ConfigService } from '@nestjs/config';
import { parseDuration } from '../libs/parse-duration';
import { RegisterDto } from './dto/register.dto';
import { UserResponse } from '../users/types/user-response.type';
import { ResponseMessageDto } from '../common/dto/response-message.dto';
import { type AuthenticatedUser } from './types/authenticated-user';

@Injectable()
export class AuthService {
  private readonly prefix: string;
  private readonly sessionAge: number;

  constructor(
    private readonly usersService: UsersService,
    private readonly sessionsManager: SessionsManagerService,
    private readonly configService: ConfigService,
  ) {
    this.prefix = this.configService.getOrThrow('session.prefix');
    this.sessionAge = parseDuration(
      this.configService.getOrThrow<string>('session.age'),
      'ms',
    );
  }

  public async login(loginDto: LoginDto, response: Response) {
    const isValidCredentials = await this.usersService.isValidCredentials(
      loginDto.email,
      loginDto.password,
    );

    if (!isValidCredentials) {
      throw new UnauthorizedException(`Invalid credentials`);
    }

    const user = await this.usersService.findByEmailOrThrow(loginDto.email);

    await this.saveSession(user, response);
    return user;
  }

  public async register(registerDto: RegisterDto, response: Response) {
    const user = await this.usersService.create(registerDto);
    await this.saveSession(user, response);
    return user;
  }

  public async logout(
    request: Request,
    response: Response,
  ): Promise<ResponseMessageDto<string>> {
    this.clearCookie(response);
    await this.sessionsManager.delete(request.cookies[this.prefix]);
    return new ResponseMessageDto('Successfully logged out');
  }

  public async saveSession(user: UserResponse, response: Response) {
    const sessionId = await this.sessionsManager.create({
      id: user.id,
      email: user.email,
    });
    this.saveCookie(response, sessionId);
  }

  public saveCookie(response: Response, sessionId: string) {
    response.cookie(this.prefix, sessionId, {
      httpOnly: true,
      maxAge: this.sessionAge,
    });
  }

  public clearCookie(response: Response) {
    response.clearCookie(this.prefix);
  }

  public async getMe(authenticatedUser: AuthenticatedUser) {
    const user = await this.usersService.findById(authenticatedUser.id);

    if (!user) {
      throw new UnauthorizedException(`User is not authenticated`);
    }

    return user;
  }
}
