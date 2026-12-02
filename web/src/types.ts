export interface BotStatus {
  online: boolean
  user: { id: string; name: string; avatar_url: string } | null
  latency_ms: number | null
  started_at: number
  uptime_seconds: number
  guild_count: number
  member_count: number
  commands_used: number
  cogs: string[]
}

export interface Guild {
  id: string
  name: string
  icon_url: string | null
  member_count: number
  channel_count: number
  role_count: number
}

export interface ActivityEvent {
  event: string
  detail: string
  timestamp: string
}

export interface CommandOption {
  name: string
  description: string
  required: boolean
  type: string
}

export interface BotCommand {
  name: string
  description: string
  type: 'slash' | 'context_menu'
  guild_only: boolean
  cog: string | null
  options: CommandOption[]
  uses: number
}

export interface BotConfig {
  welcome_enabled: boolean
  welcome_channel_id: string | null
  welcome_message: string
  jtc_enabled: boolean
  jtc_trigger_channel_id: string | null
  jtc_category_id: string | null
  jtc_admin_role_id: string | null
}

export interface ConfigOption {
  id: string
  name: string
  guild: string
}

export interface ConfigOptions {
  text_channels: ConfigOption[]
  voice_channels: ConfigOption[]
  categories: ConfigOption[]
  roles: ConfigOption[]
}

export interface AdminUser {
  id: string
  username: string
  createdAt: string
}
