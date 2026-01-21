import { User } from '../../prisma/__generated__/client';

export type UserResponse = Omit<User, 'password'>;
