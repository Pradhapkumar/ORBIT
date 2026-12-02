export type Role = "PATIENT" | "DOCTOR" | "HOSPITAL_ADMIN" | "REGULATOR" | "SYSTEM_ADMIN";

export interface User {
  id: string;
  email: string;
  username: string;
  full_name: string;
  role_name: Role;
  phone?: string;
  hospital_id?: string;
  patient_id?: string;
  permissions?: string[];
}

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user_id: string;
  username: string;
  role: Role;
  patient_id?: string;
  hospital_id?: string;
}

export interface Hospital {
  id: string;
  code: string;
  name: string;
  location: string;
  address?: string;
  contact_email?: string;
  phone?: string;
  facility_type: string;
  is_active: boolean;
  created_at: string;
}

export interface Patient {
  id: string;
  patient_id: string;
  first_name: string;
  last_name: string;
  full_name: string;
  date_of_birth: string;
  gender: string;
  blood_group: string;
  phone?: string;
  email?: string;
  address?: string;
  allergies: string[];
  key_conditions: string[];
  risk_status: "NORMAL" | "REVIEW_REQUIRED" | "HIGH_RISK";
  current_hospital_id?: string;
  current_hospital_name?: string;
  total_encounters?: number;
  total_procedures?: number;
  total_reports?: number;
  active_consents_count?: number;
  last_visit_date?: string;
  created_at: string;
  updated_at: string;
}

export interface TimelineEvent {
  id: string;
  type: "VISIT" | "DIAGNOSIS" | "MEDICATION" | "LAB" | "IMAGING" | "PROCEDURE" | "ORGAN_STATUS" | "OTHER";
  date: string;
  title: string;
  description: string;
  hospital_name: string;
  hospital_code: string;
  reference_id?: string;
  source_record_id?: string;
  details?: Record<string, any>;
}

export interface OrganHistoryItem {
  id: string;
  status: "PRESENT" | "ABSENT" | "ABNORMAL" | "TRANSPLANTED" | "POST_OPERATIVE" | "UNKNOWN" | "NEEDS_REVIEW";
  event_date: string;
  hospital_name: string;
  hospital_code: string;
  source_description: string;
  confidence?: number;
  notes?: string;
}

export interface OrganCard {
  organ: string;
  current_status: "PRESENT" | "ABSENT" | "ABNORMAL" | "TRANSPLANTED" | "POST_OPERATIVE" | "UNKNOWN" | "NEEDS_REVIEW";
  last_verified_date?: string;
  last_hospital_name?: string;
  last_hospital_code?: string;
  history: OrganHistoryItem[];
}

export interface Consent {
  id: string;
  patient_id: string;
  patient_identifier?: string;
  patient_name?: string;
  requesting_hospital_id: string;
  requesting_hospital_name?: string;
  requesting_hospital_code?: string;
  requested_scope: string;
  purpose: string;
  status: "PENDING" | "GRANTED" | "DENIED" | "REVOKED" | "EXPIRED";
  granted_at: string;
  expires_at: string;
  revoked_at?: string;
  created_at: string;
}

export interface AuditLog {
  id: string;
  actor_user_id?: string;
  actor_username?: string;
  actor_role?: string;
  hospital_id?: string;
  hospital_name?: string;
  patient_id?: string;
  patient_identifier?: string;
  action: string;
  entity_type: string;
  entity_id?: string;
  old_value?: Record<string, any>;
  new_value?: Record<string, any>;
  reason?: string;
  ip_address?: string;
  created_at: string;
}

export interface EvidenceRecord {
  id: string;
  evidence_type: string;
  description: string;
  reference_id?: string;
  is_supporting: boolean;
  source_node?: string;
  created_at: string;
}

export interface AnomalyCase {
  id: string;
  patient_id: string;
  patient_identifier?: string;
  patient_name?: string;
  organ: string;
  current_status: string;
  previous_status: string;
  risk_score: number;
  risk_category: "NORMAL" | "REVIEW_REQUIRED" | "HIGH_RISK";
  reasons: string[];
  status: "PENDING_REVIEW" | "INVESTIGATING" | "RESOLVED_NORMAL" | "RESOLVED_ANOMALY";
  assigned_to_username?: string;
  created_at: string;
  evidence_records: EvidenceRecord[];
}

export interface RegulatoryDashboard {
  total_patients: number;
  total_hospitals: number;
  total_medical_events: number;
  total_organ_events: number;
  total_audit_events: number;
  pending_reviews_count: number;
  high_risk_anomalies_count: number;
  recent_anomalies: AnomalyCase[];
}

// Phase 2 AI Types
export interface ContributingFactor {
  factor: string;
  weight: number;
  description: string;
}

export interface AIAnalysisResult {
  patient_id: string;
  organ: string;
  previous_status: string;
  current_status: string;
  classification: "NORMAL" | "VERIFIED_MEDICAL_CHANGE" | "REVIEW_REQUIRED" | "HIGH_RISK_ANOMALY";
  risk_score: number;
  risk_category: "NORMAL" | "REVIEW_REQUIRED" | "HIGH_RISK";
  reasons: string[];
  contributing_factors: ContributingFactor[];
  evidence: string[];
  missing_evidence: string[];
  recommendation: string;
  ml_anomaly_score: number;
  model_provenance: {
    engine: string;
    rules_evaluated: string[];
    ml_model: string;
    source_events_count: number;
  };
}

export interface AIPatientSummary {
  patient_id: string;
  full_name: string;
  risk_status: string;
  risk_score: number;
  key_conditions: string[];
  allergies: string[];
  major_procedures: string[];
  organ_summary: {
    target_organ: string;
    previous_status: string;
    current_status: string;
    classification: string;
  };
  verified_facts: string[];
  potential_changes: string[];
  uncertainties: string[];
  data_quality: {
    data_quality_score: number;
    quality_grade: string;
    issues: string[];
    total_encounters_verified: number;
    total_organ_traces_verified: number;
  };
  reasons: string[];
  recommendation: string;
}

export interface AIComparisonItem {
  organ: string;
  historical_status: string;
  current_status: string;
  classification: "UNCHANGED" | "IMPROVED" | "DETERIORATED" | "EXPECTED_CHANGE" | "UNEXPECTED_CHANGE" | "CONFLICT" | "STATUS_MODIFIED" | "UNKNOWN";
  reason: string;
}

export interface EvidenceGraphNode {
  id: string;
  type: string;
  position: { x: number; y: number };
  data: Record<string, any>;
}

export interface EvidenceGraphEdge {
  id: string;
  source: string;
  target: string;
  label?: string;
  animated?: boolean;
  style?: Record<string, any>;
}

export interface EvidenceGraph {
  nodes: EvidenceGraphNode[];
  edges: EvidenceGraphEdge[];
  total_nodes: number;
  total_edges: number;
}

export interface CopilotCitation {
  event_id: string;
  title: string;
  hospital: string;
  date: string;
}

export interface CopilotResponse {
  query: string;
  answer: string;
  citations: CopilotCitation[];
  patient_id: string;
  is_grounded: boolean;
  model: string;
}

export interface BenchmarkMetrics {
  total_test_samples: number;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  false_positive_rate: number;
  false_negative_rate: number;
  confusion_matrix: {
    true_positives: number;
    false_positives: number;
    true_negatives: number;
    false_negatives: number;
  };
}

export interface BenchmarkResults {
  dataset_summary: {
    total_samples: number;
    train_samples: number;
    test_samples: number;
    categories: string[];
  };
  isolation_forest_metrics: BenchmarkMetrics;
  ensemble_metrics: BenchmarkMetrics;
  terminology_benchmark: {
    total_test_phrases: number;
    organ_normalization_accuracy: number;
    negation_status_accuracy: number;
    detailed_results: Array<{
      phrase: string;
      expected_organ: string;
      normalized_organ: string;
      expected_status: string;
      detected_status: string;
      organ_match: boolean;
      status_match: boolean;
    }>;
  };
  benchmark_timestamp: string;
  benchmark_version: string;
}
