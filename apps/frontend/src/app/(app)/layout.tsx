"use client"

interface AppLayoutProps {
  children: React.ReactNode
}

function AppLayout({ children }: AppLayoutProps) {
  return (
    <main className="flex h-screen flex-col">
      {children}
    </main>
  )
}

export default AppLayout
