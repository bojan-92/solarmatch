export type Role = 'homeowner' | 'installer'

export interface User {
  id: number
  email: string
  first_name: string
  last_name: string
  company_name: string
  role: Role
}

export interface RegisterData {
  email: string
  password: string
  password_confirm: string
  first_name: string
  last_name: string
  company_name: string
  role: Role
}

export interface Page<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export type ProjectStatus = 'open' | 'closed'
export type QuoteStatus = 'pending' | 'accepted' | 'declined' | 'withdrawn'

export interface Project {
  id: number
  street_address?: string
  zip_code: string
  state: string
  monthly_bill: string
  roof_type: string
  note: string
  status: ProjectStatus
  created_at: string
}

export interface QuoteFields {
  system_size_kw: string
  total_price: string
  panel_manufacturer: string
  panel_count: number
  warranty_years: number
  annual_production_kwh: number
  message: string
}

export interface Quote extends QuoteFields {
  id: number
  price_per_watt: string
  status: QuoteStatus
  version: number
  created_at: string
}

export interface HomeownerQuote extends Quote {
  installer_company: string
}

export interface InstallerQuote extends Quote {
  project: Project
}

export interface Choice {
  value: string
  label: string
}

export interface Choices {
  states: Choice[]
  roof_types: Choice[]
}

export interface ProjectInput {
  street_address: string
  zip_code: string
  state: string
  monthly_bill: string
  roof_type: string
  note: string
}

export type QuoteFormValues = Omit<
  QuoteFields,
  'panel_count' | 'warranty_years' | 'annual_production_kwh'
> & {
  panel_count: number | ''
  warranty_years: number | ''
  annual_production_kwh: number | ''
}
