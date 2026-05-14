import { useEffect, useMemo, useRef, useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { workspacesApi, jobsApi, findingsApi, reportsApi } from '../lib/api'
import { 
  Target, Play, CheckCircle, AlertTriangle, 
  Shield, Activity, FileText, Download, Clock, TerminalSquare
} from 'lucide-react'

type ScanMode = 'multi' | 'single'

type ActivityItem = {
  ts: string
  message: string
  level: 'info' | 'success' | 'warn' | 'error'
}

export default function QuickScan() {
  const [target, setTarget] = useState('')
  const [authNote, setAuthNote] = useState('')
  const [authorized, setAuthorized] = useState(false)
  const [scanMode, setScanMode] = useState<ScanMode>('multi')
  const [selectedScans, setSelectedScans] = useState<string[]>(['dns_interrogation', 'nmap_scan'])
  const [singleScan, setSingleScan] = useState<string>('dns_interrogation')
  const [workspaceId, setWorkspaceId] = useState<string | null>(null)
  const [isScanning, setIsScanning] = useState(false)
  const [scanComplete, setScanComplete] = useState(false)
  const [activityLog, setActivityLog] = useState<ActivityItem[]>([])
  const [lastJobs, setLastJobs] = useState<any[]>([])

  const seenStatusRef = useRef<Record<string, string>>({})
  const seenCommandRef = useRef<Record<string, boolean>>({})

  const scanModules = [
    { id: 'dns_interrogation', name: 'DNS Scan', description: 'Enumerate DNS records', color: 'green' },
    { id: 'nmap_scan', name: 'Port Scan', description: 'Discover open ports & services', color: 'red' },
    { id: 'web_crawl', name: 'Web Crawl', description: 'Map website structure', color: 'yellow' },
    { id: 'nikto', name: 'Web Vulnerabilities', description: 'Scan for web vulns', color: 'orange' },
    { id: 'gobuster', name: 'Directory Brute Force', description: 'Find hidden paths', color: 'red' },
  ]

  const modulesToRun = useMemo(
    () => (scanMode === 'single' ? [singleScan] : selectedScans),
    [scanMode, singleScan, selectedScans]
  )

  const addActivity = (message: string, level: ActivityItem['level'] = 'info') => {
    setActivityLog((prev) => [
      { ts: new Date().toLocaleTimeString(), message, level },
      ...prev
    ])
  }

  // Fetch findings live so evidence appears as scans complete (real-time view).
  const { data: findings, refetch: refetchFindings } = useQuery({
    queryKey: ['findings', workspaceId],
    queryFn: async () => {
      if (!workspaceId) return []
      const response = await findingsApi.list(workspaceId)
      return response.data
    },
    enabled: !!workspaceId,
    refetchInterval: isScanning ? 2000 : false
  })

  // Poll jobs while scanning so we can show live activity and command log
  const { data: jobsData } = useQuery({
    queryKey: ['jobs-live', workspaceId],
    queryFn: async () => {
      if (!workspaceId) return []
      const response = await jobsApi.list(workspaceId)
      return response.data || []
    },
    enabled: !!workspaceId,
    refetchInterval: isScanning ? 2000 : false
  })

  useEffect(() => {
    if (!jobsData || jobsData.length === 0) return

    setLastJobs(jobsData)

    // Emit activity log entries for status transitions and commands.
    for (const job of jobsData) {
      const prevStatus = seenStatusRef.current[job.id]
      if (prevStatus !== job.status) {
        seenStatusRef.current[job.id] = job.status
        const level =
          job.status === 'success' ? 'success' :
          job.status === 'failed' ? 'error' :
          job.status === 'running' ? 'info' : 'warn'
        addActivity(`[${job.module_id}] status -> ${job.status}`, level)
      }

      const cmd = job?.execution_info?.command
      if (cmd && !seenCommandRef.current[job.id]) {
        seenCommandRef.current[job.id] = true
        addActivity(`[${job.module_id}] command: ${cmd}`, 'info')
      }
    }

    if (isScanning) {
      const allComplete = jobsData.every((j: any) => j.status === 'success' || j.status === 'failed')
      if (allComplete) {
        setIsScanning(false)
        setScanComplete(true)
        refetchFindings()
        addActivity('All selected scans completed.', 'success')
      }
    }
  }, [jobsData, isScanning, refetchFindings])

  const runScanMutation = useMutation({
    mutationFn: async () => {
      setIsScanning(true)
      setScanComplete(false)
      setActivityLog([])
      seenStatusRef.current = {}
      seenCommandRef.current = {}
      
      // Create workspace
      const workspaceResponse = await workspacesApi.create({
        name: `Quick Scan - ${target} - ${new Date().toLocaleString()}`,
        domains: target.includes('.') && !target.match(/^\d/) ? [target] : [],
        ips: target.match(/^\d/) ? [target] : [],
        notes: authNote
      })
      
      const wsId = workspaceResponse.data.id
      setWorkspaceId(wsId)
      addActivity(`Workspace created: ${wsId}`, 'info')
      
      // Authorize workspace
      await workspacesApi.authorize(wsId, authNote)
      addActivity('Authorization recorded.', 'success')
      
      // Run selected scans
      const jobs = []
      for (const moduleId of modulesToRun) {
        const jobResponse = await jobsApi.create(wsId, {
          module_id: moduleId,
          config: {
            targets: [target],
            profile: 'standard'
          }
        })
        jobs.push(jobResponse.data)
        addActivity(`Queued module: ${moduleId}`, 'info')
      }

      return { workspaceId: wsId, jobs }
    },
    onError: (err: any) => {
      setIsScanning(false)
      addActivity(`Scan start failed: ${err?.message || 'unknown error'}`, 'error')
    }
  })

  const downloadReportMutation = useMutation({
    mutationFn: async (format: 'markdown' | 'pdf' | 'json') => {
      if (!workspaceId) return
      
      // Generate reports
      await reportsApi.generate(workspaceId, {
        include_artifacts: true,
        include_raw_data: false
      })
      
      // Download specific format
      let response
      if (format === 'markdown') {
        response = await reportsApi.downloadMarkdown(workspaceId)
      } else if (format === 'pdf') {
        response = await reportsApi.downloadPDF(workspaceId)
      } else {
        response = await reportsApi.downloadJSON(workspaceId)
      }
      
      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `reconfusion_${target}_${Date.now()}.${format === 'markdown' ? 'md' : format}`)
      document.body.appendChild(link)
      link.click()
      link.remove()
    }
  })

  const handleScan = () => {
    if (!target || !authorized || modulesToRun.length === 0) return
    runScanMutation.mutate()
  }

  const toggleScan = (scanId: string) => {
    setSelectedScans(prev => 
      prev.includes(scanId) 
        ? prev.filter(id => id !== scanId)
        : [...prev, scanId]
    )
  }

  const getSeverityClass = (severity: string) => {
    const severityLower = severity.toLowerCase()
    if (severityLower === 'critical') return 'vulnerability-critical'
    if (severityLower === 'high') return 'vulnerability-high'
    if (severityLower === 'medium') return 'vulnerability-medium'
    return 'vulnerability-low'
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Quick Start Banner */}
      <div className="card border-red-600">
        <div className="flex items-center gap-3 mb-4">
          <Target className="w-8 h-8 text-red-500 animate-pulse" />
          <h2 className="text-2xl font-bold text-red-500 matrix-red-glow">QUICK SCAN INTERFACE</h2>
        </div>
        <p className="text-green-500 text-sm">
          &gt; Enter target → Select scans → Authorize → Execute
        </p>
      </div>

      {/* Target Input */}
      <div className="card-green">
        <label className="label">TARGET INPUT</label>
        <input
          type="text"
          className="input mb-4"
          placeholder="Enter domain (scanme.nmap.org) or IP address (45.33.32.156)"
          value={target}
          onChange={(e) => setTarget(e.target.value)}
          disabled={isScanning}
        />
        
        {/* Authorization */}
        <div className="border-t-2 border-green-500 pt-4 mt-4">
          <label className="label text-red-500">⚠️ AUTHORIZATION REQUIRED</label>
          <input
            type="text"
            className="input mb-3"
            placeholder="Enter authorization note (e.g., 'IST 4620 Lab - Authorized test target')"
            value={authNote}
            onChange={(e) => setAuthNote(e.target.value)}
            disabled={isScanning}
          />
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              className="w-5 h-5"
              checked={authorized}
              onChange={(e) => setAuthorized(e.target.checked)}
              disabled={isScanning}
            />
            <span className="text-red-500 font-bold">
              I CONFIRM AUTHORIZATION TO SCAN THIS TARGET
            </span>
          </label>
        </div>
      </div>

      {/* Scan Mode Selector */}
      <div className="card">
        <h3 className="text-xl font-bold text-red-500 mb-4 flex items-center gap-2">
          <Shield className="w-6 h-6" />
          SCAN MODE
        </h3>
        <div className="flex gap-3">
          <button
            className={`btn ${scanMode === 'multi' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setScanMode('multi')}
            disabled={isScanning}
          >
            MULTI-SCAN
          </button>
          <button
            className={`btn ${scanMode === 'single' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setScanMode('single')}
            disabled={isScanning}
          >
            INDIVIDUAL SCAN
          </button>
        </div>
      </div>

      {/* Scan Selection */}
      <div className="card">
        <h3 className="text-xl font-bold text-red-500 mb-4 flex items-center gap-2">
          <Shield className="w-6 h-6" />
          {scanMode === 'multi' ? 'SELECT MULTI-SCAN MODULES' : 'SELECT INDIVIDUAL SCAN'}
        </h3>
        {scanMode === 'multi' ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {scanModules.map((module) => (
              <div
                key={module.id}
                onClick={() => !isScanning && toggleScan(module.id)}
                className={`p-4 border-2 rounded cursor-pointer transition-all ${
                  selectedScans.includes(module.id)
                    ? 'border-red-500 bg-red-900/20'
                    : 'border-green-500 bg-black'
                } ${isScanning ? 'opacity-50 cursor-not-allowed' : ''}`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-bold text-green-500">{module.name}</span>
                  {selectedScans.includes(module.id) && (
                    <CheckCircle className="w-5 h-5 text-red-500" />
                  )}
                </div>
                <p className="text-xs text-green-500/70">{module.description}</p>
              </div>
            ))}
          </div>
        ) : (
          <select
            className="input"
            value={singleScan}
            onChange={(e) => setSingleScan(e.target.value)}
            disabled={isScanning}
          >
            {scanModules.map((module) => (
              <option key={module.id} value={module.id}>
                {module.name} - {module.description}
              </option>
            ))}
          </select>
        )}
      </div>

      {/* Execute Button */}
      <button
        onClick={handleScan}
        disabled={!target || !authorized || isScanning || modulesToRun.length === 0}
        className={`btn btn-primary w-full text-xl py-6 ${isScanning ? 'scanning' : ''}`}
      >
        {isScanning ? (
          <span className="flex items-center justify-center gap-3">
            <Activity className="w-6 h-6 animate-spin" />
            SCANNING IN PROGRESS...
          </span>
        ) : scanComplete ? (
          <span className="flex items-center justify-center gap-3">
            <CheckCircle className="w-6 h-6" />
            SCAN COMPLETE - VIEW RESULTS BELOW
          </span>
        ) : (
          <span className="flex items-center justify-center gap-3">
            <Play className="w-6 h-6" />
            INITIATE SCAN
          </span>
        )}
      </button>

      {/* Scanning Status */}
      {isScanning && (
        <div className="card-green">
          <div className="flex items-center gap-2 mb-3">
            <Clock className="w-5 h-5 text-green-500 animate-pulse" />
            <span className="text-green-500 font-bold">SCAN IN PROGRESS</span>
          </div>
          <div className="terminal">
            <p>&gt; Target: {target}</p>
            <p>&gt; Modules: {modulesToRun.join(', ')}</p>
            <p>&gt; Status: Running reconnaissance...</p>
            <p>&gt; Please wait, this may take 30-60 seconds</p>
          </div>
        </div>
      )}

      {/* Job Activity + Command Log */}
      {!!workspaceId && (
        <div className="card">
          <h3 className="text-xl font-bold text-red-500 mb-4 flex items-center gap-2">
            <TerminalSquare className="w-6 h-6" />
            ACTIVITY LOG (LIVE)
          </h3>
          <div className="terminal mb-4 max-h-64 overflow-auto">
            {activityLog.length === 0 ? (
              <p>&gt; No activity yet.</p>
            ) : (
              activityLog.map((item, idx) => (
                <p key={idx} className={item.level === 'error' ? 'text-red-400' : item.level === 'success' ? 'text-green-400' : 'text-green-500'}>
                  [{item.ts}] {item.message}
                </p>
              ))
            )}
          </div>

          <div className="overflow-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-red-400 border-b border-red-800">
                  <th className="py-2">Module</th>
                  <th className="py-2">Status</th>
                  <th className="py-2">Command Used</th>
                </tr>
              </thead>
              <tbody>
                {lastJobs.map((job: any) => (
                  <tr key={job.id} className="border-b border-gray-800">
                    <td className="py-2 text-green-400">{job.module_id}</td>
                    <td className="py-2 text-green-400">{job.status}</td>
                    <td className="py-2 text-green-300 break-all">
                      {job?.execution_info?.command || '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Real Vulnerability Analysis */}
      {scanComplete && findings && findings.length > 0 && (
        <div className="card border-red-600">
          <h3 className="text-xl font-bold text-red-500 mb-4 flex items-center gap-2">
            <AlertTriangle className="w-6 h-6 animate-pulse" />
            VULNERABILITY ASSESSMENT - REAL SCAN RESULTS
          </h3>
          <div className="space-y-4">
            {findings.map((finding: any) => (
              <div key={finding.id} className="border-l-4 border-red-500 pl-4 py-2">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`${getSeverityClass(finding.severity)} font-bold text-sm`}>
                    [{finding.severity.toUpperCase()}]
                  </span>
                  <span className="text-green-500 font-bold">{finding.title}</span>
                </div>
                <p className="text-green-500/80 text-sm mb-2">{finding.description}</p>
                <p className="text-xs text-green-400/80 mb-3">Category: {finding.category || 'N/A'}</p>
                
                {finding.attributes?.attack_vectors && (
                  <div className="bg-black/50 p-3 rounded border border-red-500/30 mb-2">
                    <p className="text-red-500 font-bold text-xs mb-2">POTENTIAL ATTACK VECTORS:</p>
                    <ul className="text-xs text-green-500 space-y-1">
                      {finding.attributes.attack_vectors.map((attack: string, i: number) => (
                        <li key={i}>→ {attack}</li>
                      ))}
                    </ul>
                  </div>
                )}
                
                {finding.attributes?.cves && finding.attributes.cves.length > 0 && (
                  <div className="bg-black/50 p-2 rounded border border-yellow-500/30 mb-2">
                    <p className="text-yellow-500 font-bold text-xs">CVEs: {finding.attributes.cves.join(', ')}</p>
                  </div>
                )}
                
                {finding.attributes?.recommendation && (
                  <p className="text-green-500 text-xs mt-2">
                    <span className="text-yellow-500 font-bold">RECOMMENDATION:</span> {finding.attributes.recommendation}
                  </p>
                )}

                {/* Directory enumeration / evidence details */}
                {Array.isArray(finding.attributes?.discovered_paths) && finding.attributes.discovered_paths.length > 0 && (
                  <div className="bg-black/50 p-3 rounded border border-green-700/40 mt-3">
                    <p className="text-green-300 font-bold text-xs mb-2">DISCOVERED PATHS (REAL DATA):</p>
                    <div className="max-h-40 overflow-auto space-y-1">
                      {finding.attributes.discovered_paths.map((p: any, i: number) => (
                        <p key={i} className="text-xs text-green-400">
                          [{p.status_code}] {p.url}
                        </p>
                      ))}
                    </div>
                  </div>
                )}

                {Array.isArray(finding.attributes?.paths) && finding.attributes.paths.length > 0 && (
                  <div className="bg-black/50 p-3 rounded border border-green-700/40 mt-3">
                    <p className="text-green-300 font-bold text-xs mb-2">PATH SAMPLE:</p>
                    <div className="max-h-32 overflow-auto space-y-1">
                      {finding.attributes.paths.map((p: string, i: number) => (
                        <p key={i} className="text-xs text-green-400">{p}</p>
                      ))}
                    </div>
                  </div>
                )}

                {Array.isArray(finding.attributes?.emails) && finding.attributes.emails.length > 0 && (
                  <div className="bg-black/50 p-3 rounded border border-green-700/40 mt-3">
                    <p className="text-green-300 font-bold text-xs mb-2">EMAILS FOUND:</p>
                    <div className="max-h-24 overflow-auto space-y-1">
                      {finding.attributes.emails.map((email: string, i: number) => (
                        <p key={i} className="text-xs text-green-400">{email}</p>
                      ))}
                    </div>
                  </div>
                )}

                <details className="mt-3">
                  <summary className="text-xs text-yellow-400 cursor-pointer">View raw pulled attributes</summary>
                  <pre className="terminal mt-2 text-xs whitespace-pre-wrap break-all">
                    {JSON.stringify(finding.attributes || {}, null, 2)}
                  </pre>
                </details>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* No Vulnerabilities Found */}
      {scanComplete && findings && findings.length === 0 && (
        <div className="card-green">
          <div className="flex items-center gap-2 mb-3">
            <CheckCircle className="w-6 h-6 text-green-500" />
            <span className="text-green-500 font-bold">SCAN COMPLETE - NO CRITICAL ISSUES FOUND</span>
          </div>
          <p className="text-green-500/70 text-sm">
            The scan completed successfully. No immediate vulnerabilities were detected, but review the full report for detailed findings.
          </p>
        </div>
      )}

      {/* Download Reports */}
      {scanComplete && workspaceId && (
        <div className="card-green">
          <h3 className="text-xl font-bold text-green-500 mb-4 flex items-center gap-2">
            <FileText className="w-6 h-6" />
            DOWNLOAD SCAN REPORTS
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <button 
              onClick={() => downloadReportMutation.mutate('markdown')}
              className="btn btn-secondary flex items-center justify-center gap-2"
              disabled={downloadReportMutation.isPending}
            >
              <Download className="w-5 h-5" />
              MARKDOWN
            </button>
            <button 
              onClick={() => downloadReportMutation.mutate('json')}
              className="btn btn-secondary flex items-center justify-center gap-2"
              disabled={downloadReportMutation.isPending}
            >
              <Download className="w-5 h-5" />
              JSON
            </button>
            <button 
              onClick={() => downloadReportMutation.mutate('pdf')}
              className="btn btn-secondary flex items-center justify-center gap-2"
              disabled={downloadReportMutation.isPending}
            >
              <Download className="w-5 h-5" />
              PDF
            </button>
          </div>
          {downloadReportMutation.isPending && (
            <p className="text-green-500 text-sm mt-3 text-center">Generating report...</p>
          )}
        </div>
      )}
    </div>
  )
}
