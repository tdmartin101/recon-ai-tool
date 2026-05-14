import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { workspacesApi, jobsApi } from '../lib/api'
import { CheckCircle, Play, Shield } from 'lucide-react'

export default function WorkspaceDetail() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()
  const [authNote, setAuthNote] = useState('')

  const { data: workspace, isLoading } = useQuery({
    queryKey: ['workspace', id],
    queryFn: async () => {
      const response = await workspacesApi.get(id!)
      return response.data
    },
  })

  const { data: jobs } = useQuery({
    queryKey: ['jobs', id],
    queryFn: async () => {
      const response = await jobsApi.list(id!)
      return response.data
    },
  })

  const authorizeMutation = useMutation({
    mutationFn: () => workspacesApi.authorize(id!, authNote),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workspace', id] })
    },
  })

  const runRecommendedMutation = useMutation({
    mutationFn: () => workspacesApi.runRecommended(id!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['jobs', id] })
    },
  })

  if (isLoading || !workspace) {
    return <div>Loading...</div>
  }

  const isAuthorized = !!workspace.authorization_timestamp

  return (
    <div className="max-w-7xl mx-auto">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">{workspace.name}</h1>
        <p className="text-gray-600 dark:text-gray-400">
          Created: {new Date(workspace.created_at).toLocaleDateString()}
        </p>
      </div>

      {/* Authorization Section */}
      <div className={`card mb-6 ${isAuthorized ? 'border-2 border-green-500' : 'border-2 border-yellow-500'}`}>
        <div className="flex items-start justify-between">
          <div>
            <h2 className="text-xl font-semibold mb-2 flex items-center gap-2">
              <Shield className="w-6 h-6" />
              Authorization Status
            </h2>
            {isAuthorized ? (
              <div className="text-green-600 dark:text-green-400 flex items-center gap-2">
                <CheckCircle className="w-5 h-5" />
                <span>Authorized on {new Date(workspace.authorization_timestamp).toLocaleString()}</span>
              </div>
            ) : (
              <div className="text-yellow-600 dark:text-yellow-400">
                ⚠️ Authorization required before running reconnaissance
              </div>
            )}
          </div>
        </div>

        {!isAuthorized && (
          <div className="mt-4">
            <label className="label">Authorization Note (e.g., Lab name, permission source)</label>
            <input
              type="text"
              className="input mb-3"
              placeholder="IST 4620 Lab Environment"
              value={authNote}
              onChange={(e) => setAuthNote(e.target.value)}
            />
            <label className="flex items-center gap-2 mb-4">
              <input type="checkbox" required />
              <span className="text-sm">I confirm I am authorized to test these targets</span>
            </label>
            <button
              onClick={() => authorizeMutation.mutate()}
              className="btn btn-primary"
            >
              Authorize Workspace
            </button>
          </div>
        )}
      </div>

      {/* Scope Information */}
      <div className="card mb-6">
        <h2 className="text-xl font-semibold mb-4">Scope</h2>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <h3 className="font-medium mb-2">Domains ({workspace.domains.length})</h3>
            <ul className="text-sm space-y-1">
              {workspace.domains.map((domain: string, i: number) => (
                <li key={i} className="text-gray-600 dark:text-gray-400">• {domain}</li>
              ))}
            </ul>
          </div>
          <div>
            <h3 className="font-medium mb-2">IPs/CIDRs ({workspace.ips.length})</h3>
            <ul className="text-sm space-y-1">
              {workspace.ips.map((ip: string, i: number) => (
                <li key={i} className="text-gray-600 dark:text-gray-400">• {ip}</li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      {isAuthorized && (
        <div className="card mb-6">
          <h2 className="text-xl font-semibold mb-4">Quick Actions</h2>
          <button
            onClick={() => runRecommendedMutation.mutate()}
            className="btn btn-primary flex items-center gap-2"
            disabled={runRecommendedMutation.isPending}
          >
            <Play className="w-5 h-5" />
            {runRecommendedMutation.isPending ? 'Starting...' : 'Run Recommended Recon'}
          </button>
        </div>
      )}

      {/* Recent Jobs */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Recent Jobs</h2>
        {jobs && jobs.length > 0 ? (
          <div className="space-y-2">
            {jobs.slice(0, 5).map((job: any) => (
              <div key={job.id} className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-700 rounded">
                <div>
                  <div className="font-medium">{job.module_id}</div>
                  <div className="text-sm text-gray-600 dark:text-gray-400">
                    {new Date(job.created_at).toLocaleString()}
                  </div>
                </div>
                <span className={`px-3 py-1 rounded text-sm ${
                  job.status === 'success' ? 'bg-green-100 text-green-800' :
                  job.status === 'running' ? 'bg-blue-100 text-blue-800' :
                  job.status === 'failed' ? 'bg-red-100 text-red-800' :
                  'bg-gray-100 text-gray-800'
                }`}>
                  {job.status}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center text-gray-500 py-8">
            No jobs yet. Run recommended recon to get started.
          </div>
        )}
      </div>
    </div>
  )
}
