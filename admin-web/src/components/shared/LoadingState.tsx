import { Loader2 } from 'lucide-react'

export function LoadingState() {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-muted-foreground">
      <Loader2 className="w-5 h-5 animate-spin mb-3 text-muted-foreground" />
      <p className="text-sm font-medium">Loading...</p>
    </div>
  )
}
