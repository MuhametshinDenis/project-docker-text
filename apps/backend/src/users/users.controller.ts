import { Body, Controller, Post } from '@nestjs/common';
import { UsersService } from './users.service';

@Controller('v1/users')
export class UsersController {
  constructor(private readonly usersService: UsersService) {}

  @Post()
  public async create(@Body() createUser: any) {
    return this.usersService.create(createUser);
  }
}
