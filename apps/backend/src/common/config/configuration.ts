export default () => ({
  application: {
    port: parseInt(process.env.NEST_APPLICATION_PORT || '8080', 10),
  },
  database: {
    username: process.env.DATABASE_USERNAME,
    password: process.env.DATABASE_PASSWORD,
    host: process.env.DATABASE_HOST,
    port: parseInt(process.env.DATABASE_PORT || '5432', 10),
    url: process.env.DATABASE_URL,
  },
  redis: {
    username: process.env.REDIS_USERNAME,
    password: process.env.REDIS_PASSWORD,
    host: process.env.REDIS_HOST,
    port: parseInt(process.env.REDIS_PORT || '6379', 10),
    url: process.env.REDIS_URL,
    aiQueueName: process.env.REDIS_AI_QUEUE_NAME || 'ai:queue',
  },
  session: {
    prefix: process.env.SESSION_PREFIX,
    age: process.env.SESSION_AGE,
  },
  cors: {
    origin: process.env.CORS_ORIGIN,
    methods: process.env.CORS_METHODS,
  },
});
