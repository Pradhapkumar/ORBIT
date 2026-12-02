const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

function getAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("orbit_access_token");
}

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const token = getAuthToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const url = `${API_BASE}${endpoint}`;
  const res = await fetch(url, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let errorDetail = "API Request failed";
    try {
      const errJson = await res.json();
      errorDetail = errJson.detail?.message || errJson.detail || errJson.message || `Error ${res.status}`;
    } catch {
      errorDetail = `HTTP ${res.status}: ${res.statusText}`;
    }
    throw new Error(errorDetail);
  }

  return res.json();
}

export const api = {
  // Auth
  login: (data: { username_or_email: string; password: string }) =>
    request<any>("/auth/login", { method: "POST", body: JSON.stringify(data) }),
  getMe: () => request<any>("/auth/me"),
  refreshToken: (refresh_token: string) =>
    request<any>("/auth/refresh", { method: "POST", body: JSON.stringify({ refresh_token }) }),

  // Patients
  getPatients: (q?: string) =>
    request<any[]>(`/patients${q ? `?q=${encodeURIComponent(q)}` : ""}`),
  getPatient: (id: string) =>
    request<any>(`/patients/${encodeURIComponent(id)}`),
  getPatientTimeline: (id: string) =>
    request<any[]>(`/patients/${encodeURIComponent(id)}/timeline`),
  getPatientOrganStatus: (id: string) =>
    request<any[]>(`/patients/${encodeURIComponent(id)}/organ-status`),

  // Encounters & Clinical
  createEncounter: (data: any) =>
    request<any>("/encounters", { method: "POST", body: JSON.stringify(data) }),
  createMedicalEvent: (data: any) =>
    request<any>("/medical-events", { method: "POST", body: JSON.stringify(data) }),
  recordOrganStatus: (data: any) =>
    request<any>("/organ-status", { method: "POST", body: JSON.stringify(data) }),

  // Hospitals
  getHospitals: () =>
    request<any[]>("/hospitals"),
  getHospital: (id: string) =>
    request<any>(`/hospitals/${id}`),

  // Consents
  getConsents: () =>
    request<any[]>("/consents"),
  createConsent: (data: any) =>
    request<any>("/consents", { method: "POST", body: JSON.stringify(data) }),
  revokeConsent: (id: string, reason: string) =>
    request<any>(`/consents/${id}/revoke`, { method: "POST", body: JSON.stringify({ reason }) }),

  // Audit & Regulatory
  getAuditTrail: (params?: { patient_id?: string; action?: string; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.patient_id) sp.append("patient_id", params.patient_id);
    if (params?.action) sp.append("action", params.action);
    if (params?.limit) sp.append("limit", params.limit.toString());
    const qs = sp.toString();
    return request<any[]>(`/audit${qs ? `?${qs}` : ""}`);
  },
  getRegulatoryDashboard: () =>
    request<any>("/regulatory/dashboard"),
  getAnomalyCase: (id: string) =>
    request<any>(`/regulatory/anomalies/${id}`),

  // Phase 2 AI Intelligence Engine
  analyzePatientAI: (patientId: string) =>
    request<any>(`/ai/analyze-patient/${patientId}`, { method: "POST" }),
  getPatientAISummary: (patientId: string) =>
    request<any>(`/ai/patient/${patientId}/summary`),
  getPatientAIComparison: (patientId: string) =>
    request<any[]>(`/ai/patient/${patientId}/comparison`),
  getPatientEvidenceGraph: (patientId: string) =>
    request<any>(`/ai/patient/${patientId}/evidence-graph`),
  queryClinicalCopilot: (patientId: string, query: string) =>
    request<any>("/ai/copilot/query", {
      method: "POST",
      body: JSON.stringify({ patient_id: patientId, query }),
    }),
  analyzeDocumentText: (documentText: string, documentTitle?: string) =>
    request<any>("/ai/documents/analyze", {
      method: "POST",
      body: JSON.stringify({ document_text: documentText, document_title: documentTitle }),
    }),
  getAIEvaluationMetrics: () =>
    request<any>("/ai/evaluation/metrics"),
  reviewAnomalyCase: (caseId: string, status: string, justification: string) =>
    request<any>(`/ai/anomalies/${caseId}/review`, {
      method: "POST",
      body: JSON.stringify({ status, justification }),
    }),

  // Phase 3: Investigation & Accountability Engine
  listInvestigationCases: (params?: { status?: string; risk_category?: string; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.status) sp.append("status", params.status);
    if (params?.risk_category) sp.append("risk_category", params.risk_category);
    if (params?.limit) sp.append("limit", params.limit.toString());
    const qs = sp.toString();
    return request<any>(`/investigation/cases${qs ? `?${qs}` : ""}`);
  },
  transitionInvestigationCase: (caseId: string, new_status: string, justification: string, assignee_id?: string) =>
    request<any>(`/investigation/${caseId}/transition`, {
      method: "POST",
      body: JSON.stringify({ new_status, justification, assignee_id }),
    }),
  addInvestigationEvidence: (caseId: string, data: { evidence_type: string; description: string; reference_id?: string; is_supporting?: boolean; source_node?: string }) =>
    request<any>(`/investigation/${caseId}/evidence`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getInvestigationReport: (caseId: string) =>
    request<any>(`/investigation/${caseId}/report`),
  getIntegrityCheck: (patientId: string) =>
    request<any>(`/integrity/${patientId}`),
  getAlerts: (params?: { severity?: string; unread_only?: boolean; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.severity) sp.append("severity", params.severity);
    if (params?.unread_only) sp.append("unread_only", "true");
    if (params?.limit) sp.append("limit", params.limit.toString());
    const qs = sp.toString();
    return request<any>(`/alerts${qs ? `?${qs}` : ""}`);
  },
  getAlertSummary: () => request<any>("/alerts/summary"),
  markAlertRead: (alertId: string) =>
    request<any>(`/alerts/${alertId}/read`, { method: "POST" }),
  verifyAuditChain: (limit?: number) =>
    request<any>(`/audit/verify-chain${limit ? `?limit=${limit}` : ""}`),

  // Phase 4: Advanced Multimodal & Predictive Intelligence
  analyzeMultimodal: (data: { patient_id: string; organ?: string; document_text?: string; image_comparison_state?: string }) =>
    request<any>("/ai/multimodal/analyze", { method: "POST", body: JSON.stringify(data) }),
  compareDocuments: (data: { document_a: string; document_b: string; label_a?: string; label_b?: string }) =>
    request<any>("/ai/documents/compare", { method: "POST", body: JSON.stringify(data) }),
  compareImages: (data: { patient_id?: string; organ?: string; scenario?: string; date_a?: string; date_b?: string }) =>
    request<any>("/ai/images/compare", { method: "POST", body: JSON.stringify(data) }),
  getPatientTrends: (patientId: string) =>
    request<any>(`/ai/patients/${encodeURIComponent(patientId)}/trends`),
  getPatientCareGaps: (patientId: string) =>
    request<any>(`/ai/patients/${encodeURIComponent(patientId)}/care-gaps`),
  getPatientPredictions: (patientId: string) =>
    request<any>(`/ai/patients/${encodeURIComponent(patientId)}/predictions`),
  queryMultimodalCopilot: (patientId: string, query: string) =>
    request<any>("/ai/copilot/multimodal-query", {
      method: "POST",
      body: JSON.stringify({ patient_id: patientId, query }),
    }),
  getComparisonMetrics: () =>
    request<any>("/ai/metrics/comparison"),
  getModelRegistry: () =>
    request<any>("/ai/models"),
  simulateScenario: (scenarioType: string) =>
    request<any>("/ai/simulator/scenario", {
      method: "POST",
      body: JSON.stringify({ scenario_type: scenarioType }),
    }),
  simulateWhatIf: (data: { base_scenario: string; add_procedure?: boolean; add_consent?: boolean; set_image_state?: string; add_cross_hospital_conflict?: boolean; temporal_gap_days?: number }) =>
    request<any>("/ai/simulator/what-if", {
      method: "POST",
      body: JSON.stringify(data),
    }),
};
