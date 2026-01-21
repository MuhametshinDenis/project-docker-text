import { User } from '../../prisma/__generated__/client';

export type CreateUser = Pick<
  User,
  'email' | 'password' | 'firstName' | 'lastName'
>;
