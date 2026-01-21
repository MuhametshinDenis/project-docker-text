import { AuthenticatedUser } from '../../auth/types/authenticated-user';

declare module 'express' {
  interface Request {
    user?: AuthenticatedUser;
  }
}
