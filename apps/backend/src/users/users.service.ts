import {
  ConflictException,
  Injectable,
  NotFoundException,
} from '@nestjs/common';
import { PrismaService } from '../prisma/prisma.service';
import { CreateUser } from './types/create-user.type';
import * as bcrypt from 'bcrypt';
import { UserResponse } from './types/user-response.type';

@Injectable()
export class UsersService {
  private readonly userSelect = {
    id: true,
    email: true,
    firstName: true,
    lastName: true,
    createdAt: true,
    updatedAt: true,
  };

  constructor(private readonly prisma: PrismaService) {}

  public async create(data: CreateUser): Promise<UserResponse> {
    // Нормализуем email
    const normalizedEmail = data.email.trim().toLowerCase();
    
    const user = await this.findByEmail(normalizedEmail);

    if (user) {
      throw new ConflictException(
        `User with email ${normalizedEmail} already exists`,
      );
    }

    const hashedPassword = await bcrypt.hash(data.password, 10);
    return this.prisma.user.create({
      data: {
        email: normalizedEmail,
        password: hashedPassword,
        firstName: data.firstName.trim(),
        lastName: data.lastName.trim(),
      },
      select: this.userSelect,
    });
  }

  public async findById(id: number): Promise<UserResponse | null> {
    return this.prisma.user.findUnique({
      where: {
        id: id,
      },
      select: this.userSelect,
    });
  }

  public async findByEmail(email: string): Promise<UserResponse | null> {
    if (!email || typeof email !== 'string') {
      return null;
    }
    
    return this.prisma.user.findUnique({
      where: {
        email: email.trim().toLowerCase(),
      },
      select: this.userSelect,
    });
  }

  public async findByEmailOrThrow(email: string): Promise<UserResponse> {
    const user = await this.prisma.user.findUnique({
      where: {
        email,
      },
      select: this.userSelect,
    });

    if (!user) {
      throw new NotFoundException(`User with email ${email} not found`);
    }

    return user;
  }

  public async isValidCredentials(
    email: string,
    password: string,
  ): Promise<boolean> {
    const user = await this.prisma.user.findUnique({
      where: { email },
    });

    if (!user) {
      return false;
    }

    return await bcrypt.compare(password, user.password);
  }
}
