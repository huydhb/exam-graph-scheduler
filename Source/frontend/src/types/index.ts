export interface Course { id: string; name: string; studentCount: number }
export interface ConflictEdge { source: string; target: string; sharedStudents: number }
export interface HealthResponse { status: 'ok'; service: string; version: string }
