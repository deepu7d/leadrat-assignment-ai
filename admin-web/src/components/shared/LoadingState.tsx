import { Loader2 } from 'lucide-react'

export function LoadingState() {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-slate-500">
      <Loader2 className="w-5 h-5 animate-spin mb-3 text-slate-400" />
      <p className="text-sm font-medium">Loading...</p>
    </div>
  )
}
