import { cn, haptic, host, Tip, useQuery } from '@hermes/plugin-sdk'
import { jsx, jsxs } from 'react/jsx-runtime'

const ID = 'minimax-quota'
let pluginContext

function duration(ms) {
  const minutes = Math.max(0, Math.ceil(ms / 60000))
  if (minutes < 60) return `${minutes}m`
  const hours = Math.floor(minutes / 60)
  const rest = minutes % 60
  return rest ? `${hours}h ${rest}m` : `${hours}h`
}

function describe(window) {
  const quota = window.limit
    ? `${window.remaining}/${window.limit} left (${window.remaining_percent}%)`
    : `${window.remaining_percent}% left`
  return `${window.label}: ${quota}, resets ${duration(window.reset_at - Date.now())}`
}

function Chip() {
  const query = useQuery({
    queryKey: [ID, 'quota'],
    queryFn: () => pluginContext.rest('/quota', { timeoutMs: 20000 }),
    refetchInterval: 60000,
    staleTime: 30000,
    retry: 1
  })
  const current = query.data?.windows?.find(window => window.id === '5h')
  const weekly = query.data?.windows?.find(window => window.id === 'weekly')
  let label = 'MiniMax …'
  let tip = 'Loading MiniMax quota'
  if (query.isError) {
    label = 'MiniMax !'
    tip = `MiniMax quota error: ${query.error?.message || 'unknown error'}`
  } else if (current) {
    label = `MiniMax ${current.remaining_percent}%`
    tip = [describe(current), weekly ? describe(weekly) : null, 'Click to refresh'].filter(Boolean).join(' · ')
  }
  return jsx(Tip, {
    label: tip,
    children: jsxs('button', {
      className: cn('inline-flex h-full items-center gap-1 px-1.5 text-[0.6875rem] transition-colors', 'text-(--ui-text-tertiary) hover:bg-(--chrome-action-hover) hover:text-foreground'),
      type: 'button',
      onClick: () => { haptic('tap'); query.refetch(); host.notify({ kind: 'info', message: 'Refreshing MiniMax quota…' }) },
      children: [jsx('span', { 'aria-hidden': true, children: query.isFetching ? '◌' : '◉' }), jsx('span', { children: label })]
    })
  })
}

export default {
  id: ID,
  name: 'MiniMax Quota',
  register(ctx) {
    pluginContext = ctx
    ctx.register({ id: 'chip', area: 'statusBar.right', order: 125, render: () => jsx(Chip, {}) })
  }
}
