export class ResponseMessageDto<T> {
  message: T;

  constructor(message: T) {
    this.message = message;
  }
}
