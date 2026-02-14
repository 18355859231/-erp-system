# Design Document: Report Accuracy Fix

## Overview

This design addresses the critical issue of inaccurate documentation in the project report (`docs/report/软件开发与网络实践综合设计报告(25秋).md`). The report currently claims several features and services are implemented when they are not, creating confusion about the actual system capabilities.

The solution will systematically identify all inaccuracies and correct them by:
1. Removing references to unimplemented services (Neo4j, Photo Service)
2. Correcting feature descriptions to match actual implementations
3. Updating technology stack and architecture sections
4. Ensuring all code examples reflect actual code

## Architecture

The fix will be implemented as a document transformation process:

```
Input: Current Report (with inaccuracies)
  ↓
Verification: Compare claims against codebase
  ↓
Transformation: Remove/correct inaccurate sections
  ↓
Output: Corrected Report (accurate documentation)
```

## Components and Interfaces

### Component 1: Inaccuracy Detector

**Purpose**: Identify all inaccurate claims in the report

**Input**: 
- Report markdown file
- Codebase files (for verification)

**Output**:
- List of inaccurate claims with line numbers
- Classification (unimplemented service, incorrect feature description, etc.)

**Logic**:
1. Parse report to extract all feature claims
2. Check codebase for corresponding implementations
3. Flag mismatches

### Component 2: Neo4j Reference Remover

**Purpose**: Remove all Neo4j references from the report

**Sections to modify**:
- Technology stack (section 2.1.5)
- Database configuration examples
- Architecture diagrams
- Deployment information

**Specific removals**:
- "Neo4j 5.15.0 (图数据库，本地部署)" from technology list
- Neo4j configuration in config.py examples
- "Neo4j已配置但未在当前版本中深度应用" disclaimers
- Neo4j Browser from tools list

### Component 3: Photo Service Reference Remover

**Purpose**: Remove all photo service references from the report

**Sections to modify**:
- Deployment architecture (section 2.1.1)
- Technology stack
- Docker containers list
- Code examples in config.py
- API response examples

**Specific removals**:
- "照片服务: 部署在虚拟机Docker容器中(端口9999)"
- "照片服务容器: erp-api-photo"
- PHOTO_SERVICE_URL configuration
- photo_url fields in API response examples
- Photo service URL format documentation

### Component 4: Feature Description Corrector

**Purpose**: Ensure feature descriptions match actual implementations

**Features to verify and correct**:

1. **Order Cancellation** (Line 315)
   - Current: Listed as "订单取消功能"
   - Actual: Implemented via DELETE /api/orders/{id} endpoint
   - Action: Keep but ensure description matches implementation

2. **Author Management** (Lines 347-351)
   - Current: Lists 4 features
   - Actual: All 4 are implemented (list, query, register, delete)
   - Action: Keep but verify descriptions match code

### Component 5: Technology Stack Updater

**Purpose**: Update technology stack to show only actually used technologies

**Current inaccuracies**:
- Lists Neo4j as configured but not used
- Lists photo service as deployed
- Lists Neo4j Browser as a tool

**Corrections**:
- Remove Neo4j entirely
- Remove photo service references
- Keep only: PostgreSQL, MongoDB, Redis
- Update deployment architecture diagram

### Component 6: Code Example Verifier

**Purpose**: Ensure all code examples match actual code

**Examples to verify**:
1. config.py examples (remove PHOTO_SERVICE_URL, NEO4J_CONFIG)
2. API response examples (remove photo_url fields)
3. Database connection examples
4. Docker compose examples

## Data Models

### Inaccuracy Record

```python
{
  "line_number": int,
  "section": str,
  "claim": str,
  "actual_status": str,  # "not_implemented", "partially_implemented", "incorrectly_described"
  "correction_needed": str
}
```

### Section Modification

```python
{
  "section_name": str,
  "start_line": int,
  "end_line": int,
  "modification_type": str,  # "remove", "replace", "update"
  "new_content": str
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: No Unimplemented Service References

*For any* technology or service mentioned in the report, that technology or service should have corresponding implementation in the codebase or be explicitly marked as "not implemented"

**Validates: Requirements 2.1, 3.1, 6.1**

### Property 2: Feature Claims Match Implementation

*For any* feature listed in the功能需求 section, there should be corresponding route handlers and database operations in the codebase

**Validates: Requirements 1.1, 4.1, 5.1**

### Property 3: Code Examples Match Actual Code

*For any* code example in the report, the code should match the actual implementation in the codebase (allowing for minor formatting differences)

**Validates: Requirements 8.1, 8.2, 8.3**

### Property 4: Technology Stack Completeness

*For any* technology listed in the technology stack section, that technology should be actually used in the system (not just configured)

**Validates: Requirements 6.2, 6.3**

### Property 5: Architecture Diagram Accuracy

*For any* component shown in architecture diagrams, that component should exist in the actual deployment

**Validates: Requirements 7.1, 7.2, 7.3**

## Error Handling

### Missing Implementations

When a claimed feature has no implementation:
- Log the discrepancy
- Remove the claim from the report
- Add to removal report for user review

### Partially Implemented Features

When a feature is partially implemented:
- Log the partial implementation
- Update description to match actual implementation
- Note limitations in the report

### Ambiguous Claims

When a claim is ambiguous:
- Flag for manual review
- Provide context from codebase
- Ask user for clarification

## Testing Strategy

### Unit Tests

1. **Test Neo4j Reference Detection**
   - Input: Report sections mentioning Neo4j
   - Expected: All Neo4j references identified
   - Validates: Component 2 works correctly

2. **Test Photo Service Reference Detection**
   - Input: Report sections mentioning photo service
   - Expected: All photo service references identified
   - Validates: Component 3 works correctly

3. **Test Feature Verification**
   - Input: Feature claim + codebase
   - Expected: Correct implementation status
   - Validates: Component 1 works correctly

### Integration Tests

1. **Test Complete Report Correction**
   - Input: Full report with known inaccuracies
   - Expected: Corrected report with all inaccuracies fixed
   - Validates: All components work together

2. **Test Code Example Verification**
   - Input: Code examples from report + actual code files
   - Expected: Mismatches identified and corrected
   - Validates: Component 6 works correctly

### Manual Verification

After automated corrections:
1. Review removed sections for accuracy
2. Verify corrected descriptions match implementation
3. Check that no valid content was removed
4. Ensure report still flows logically

## Implementation Notes

### Specific Line Numbers to Modify

Based on the report analysis:

1. **Line 315**: "订单取消功能" - Verify implementation, keep if correct
2. **Lines 347-351**: Author management features - Verify all 4 features, keep if correct
3. **Line 376**: Neo4j disclaimer - Remove entirely
4. **Line 420**: Neo4j in technology list - Remove
5. **Line 422**: Photo service deployment - Remove
6. **Line 430**: Photo service container - Remove
7. **Line 431**: Neo4j in local services - Remove
8. **Line 441**: Neo4j Browser in tools - Remove
9. **Lines 536-549**: Neo4j section - Remove entirely
10. **Lines 571-579**: Photo service section - Remove entirely
11. **Lines 760-761**: PHOTO_SERVICE_URL in config - Remove

### Sections to Completely Remove

1. Neo4j database description (lines 536-549)
2. Photo service description (lines 571-579)
3. Neo4j configuration examples
4. Photo service URL examples in API responses

### Sections to Update

1. Technology stack list (remove Neo4j, photo service)
2. Deployment architecture (remove non-existent containers)
3. Tools list (remove Neo4j Browser)
4. config.py examples (remove NEO4J_CONFIG, PHOTO_SERVICE_URL)
5. API response examples (remove photo_url fields)

## Validation Checklist

After corrections, verify:
- [ ] No Neo4j references remain
- [ ] No photo service references remain
- [ ] All listed features are actually implemented
- [ ] All code examples match actual code
- [ ] Technology stack shows only used technologies
- [ ] Architecture diagrams show only existing components
- [ ] Report still reads coherently
- [ ] No valid content was accidentally removed
