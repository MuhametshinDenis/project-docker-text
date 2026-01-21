import { apiInstance } from "./api-instance"
import type { LoginRequest, RegisterRequest, AuthResponse, User } from "@/types/auth.type"

export const authApi = {
  /**
   * Вход в систему
   */
  login: async (credentials: LoginRequest): Promise<AuthResponse> => {
    const response = await apiInstance.post<AuthResponse>(
      "/v1/auth/login",
      credentials
    )
    return response.data
  },

  /**
   * Регистрация нового пользователя
   */
  register: async (data: RegisterRequest): Promise<AuthResponse> => {
    const response = await apiInstance.post<AuthResponse>(
      "/v1/auth/register",
      data
    )
    return response.data
  },

  /**
   * Выход из системы
   */
  logout: async (): Promise<void> => {
    await apiInstance.post("/v1/auth/logout")
  },

  /**
   * Получить текущего пользователя
   */
  getMe: async (): Promise<User> => {
    const response = await apiInstance.get<User>("/v1/auth/me")
    return response.data
  },
}
