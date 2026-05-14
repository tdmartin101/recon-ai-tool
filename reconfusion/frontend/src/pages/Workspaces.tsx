import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { workspacesApi } from '../lib/api'
import { useNavigate } from 'react-router-dom'
import { Plus, Folder, Calendar } from 'lucide-react'

export default function Workspaces() {
  const [showForm, setShowForm] = useState(false)
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const { data: workspaces, isLoading } = useQuery({
    queryKey: ['workspaces'],
    queryFn: async () => {
      const response = await workspacesApi.list()
      return response.data
    },
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => workspacesApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workspaces'] })
      setShowForm(false)
    },
  })

  const [formData, setFormData] = useState({
    name: '',
    domains: '',
    ips: '',
    org_name: '',
    notes: '',
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createMutation.mutate({
      name: formData.name,
      domains: formData.domains.split('\n').filter(d => d.trim()),
      ips: formData.ips.split('\n').filter(i => i.trim()),
      org_name: formData.org_name || null,
      notes: formData.notes || null,
    })
  }

  if (isLoading) {
    return <div>Loading...</div>
  }

  return (
    <div className="max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Workspaces</h1>
        <button
          onClick={() => setShowForm(true)}
          className="btn btn-primary flex items-center gap-2"
        >
          <Plus className="w-5 h-5" />
          New Workspace
        </button>
      </div>

      {showForm && (
        <div className="card mb-6">
          <h2 className="text-xl font-semibold mb-4">Create New Workspace</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="label">Workspace Name *</label>
              <input
                type="text"
                className="input"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required
              />
            </div>

            <div>
              <label className="label">Domains (one per line)</label>
              <textarea
                className="input"
                rows={3}
                placeholder="example.com&#10;test.com"
                value={formData.domains}
                onChange={(e) => setFormData({ ...formData, domains: e.target.value })}
              />
            </div>

            <div>
              <label className="label">IPs/CIDRs (one per line)</label>
              <textarea
                className="input"
                rows={3}
                placeholder="192.168.1.1&#10;10.0.0.0/24"
                value={formData.ips}
                onChange={(e) => setFormData({ ...formData, ips: e.target.value })}
              />
            </div>

            <div>
              <label className="label">Organization Name</label>
              <input
                type="text"
                className="input"
                value={formData.org_name}
                onChange={(e) => setFormData({ ...formData, org_name: e.target.value })}
              />
            </div>

            <div>
              <label className="label">Notes</label>
              <textarea
                className="input"
                rows={2}
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
              />
            </div>

            <div className="flex gap-2">
              <button type="submit" className="btn btn-primary">Create Workspace</button>
              <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary">
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {workspaces?.map((workspace: any) => (
          <div
            key={workspace.id}
            className="card cursor-pointer hover:shadow-lg transition-shadow"
            onClick={() => navigate(`/workspaces/${workspace.id}`)}
          >
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center gap-2">
                <Folder className="w-5 h-5 text-primary-600" />
                <h3 className="text-lg font-semibold">{workspace.name}</h3>
              </div>
              {workspace.authorization_timestamp && (
                <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                  Authorized
                </span>
              )}
            </div>

            <div className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
              <div>Domains: {workspace.domains.length}</div>
              <div>IPs: {workspace.ips.length}</div>
              {workspace.org_name && <div>Org: {workspace.org_name}</div>}
              <div className="flex items-center gap-1 text-xs">
                <Calendar className="w-3 h-3" />
                {new Date(workspace.created_at).toLocaleDateString()}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
