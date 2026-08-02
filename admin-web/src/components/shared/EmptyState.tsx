export function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex items-center justify-center py-16 text-muted-foreground text-sm font-medium bg-muted/50 rounded-lg border border-dashed border-border m-4">
      {message}
    </div>
  )
}
