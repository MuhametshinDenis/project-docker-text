"use client"

import { QueryClient, QueryClientProvider } from "@tanstack/react-query"

interface ReactQueryLayoutProps {
  children: React.ReactNode
}

const queryClient = new QueryClient()

function ReactQueryLayout({ children }: ReactQueryLayoutProps) {
  return (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  )
}

export default ReactQueryLayout
