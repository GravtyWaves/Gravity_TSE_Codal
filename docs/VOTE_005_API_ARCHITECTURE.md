# Vote #005: API Architecture & Design Standards

**Date:** 2025-11-13  
**Proposed by:** Dr. Sarah Chen (Chief Architect)  
**Topic:** Approve comprehensive API architecture design for TSE Codal service  
**Required:** 6/9 votes (Architecture Decision)

---

## 📋 BACKGROUND

We need to establish comprehensive API architecture standards before implementing endpoints. This includes:
- Endpoint structure and naming conventions
- Pagination strategy
- Response format standards
- Error handling approach
- Authentication/authorization (future)
- Rate limiting strategy

---

## 🎯 PROPOSAL

### **Option A: RESTful + JSON:API Standard (RECOMMENDED)**

**Endpoint Structure:**
```
/api/v1/companies
/api/v1/companies/{id}
/api/v1/reports
/api/v1/reports/{id}/balance-sheet
/api/v1/upload/single
/api/v1/upload/batch
```

**Pagination:**
- Offset-based pagination with `limit` and `offset`
- Default: `limit=50`, `offset=0`
- Max limit: 1000
- Return total count in response

**Response Format:**
```json
{
  "success": true,
  "data": { ... },
  "meta": {
    "total": 1000,
    "limit": 50,
    "offset": 0
  }
}
```

**Error Format:**
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": [...]
  }
}
```

**Benefits:**
- ✅ Industry standard (JSON:API)
- ✅ Consistent response structure
- ✅ Built-in FastAPI support
- ✅ Easy to test and document
- ✅ Client-friendly error messages

---

### **Option B: GraphQL-Based API**

**Single Endpoint:**
```
POST /graphql
```

**Query Example:**
```graphql
query {
  company(id: "1") {
    symbol
    name_fa
    reports {
      fiscal_year
      balance_sheet { ... }
    }
  }
}
```

**Benefits:**
- ✅ Flexible client queries
- ✅ Reduce over-fetching
- ✅ Single endpoint

**Drawbacks:**
- ❌ More complex implementation
- ❌ Requires additional libraries
- ❌ Slower initial development
- ❌ Harder to cache

---

### **Option C: Hybrid Approach (REST + GraphQL)**

**Both REST and GraphQL:**
- REST for simple CRUD operations
- GraphQL for complex queries

**Benefits:**
- ✅ Flexibility for clients
- ✅ Best of both worlds

**Drawbacks:**
- ❌ Maintenance overhead
- ❌ Duplicate code
- ❌ Inconsistent client experience

---

## 📊 DETAILED SPECIFICATIONS (OPTION A)

### **1. Authentication Strategy:**
- Phase 1: No authentication (internal service)
- Phase 2: JWT-based authentication
- Phase 3: OAuth2 + RBAC

### **2. Pagination Standards:**
```python
from pydantic import BaseModel, Field

class PaginationParams(BaseModel):
    limit: int = Field(50, ge=1, le=1000)
    offset: int = Field(0, ge=0)

class PaginatedResponse(BaseModel):
    success: bool = True
    data: list
    meta: dict  # {total, limit, offset}
```

### **3. Error Codes:**
- `VALIDATION_ERROR` - Input validation failed
- `NOT_FOUND` - Resource not found
- `DATABASE_ERROR` - Database operation failed
- `PARSER_ERROR` - MHTML parsing failed
- `INTERNAL_ERROR` - Unexpected server error

### **4. Rate Limiting:**
- Default: 100 requests/minute per IP
- Upload endpoints: 10 requests/minute
- Implement using FastAPI middleware

### **5. Versioning:**
- URL-based versioning: `/api/v1/`
- Future versions: `/api/v2/`
- Maintain v1 for 12 months after v2 release

---

## 🗳️ VOTING

**Discussion Period:** 2025-11-13 to 2025-11-13 (Fast-track decision)

### **Votes:**

✅ **Dr. Sarah Chen** (Chief Architect) - **Approve Option A**  
**Reasoning:** RESTful + JSON:API is industry standard, FastAPI has excellent support, and it's the fastest path to production. GraphQL adds unnecessary complexity for our use case.

✅ **Elena Volkov** (Backend Developer) - **Approve Option A**  
**Reasoning:** FastAPI's automatic OpenAPI/Swagger docs work perfectly with REST. Option A provides fastest development velocity. JSON:API standard is well-documented and client-friendly.

✅ **Dr. Aisha Patel** (Database Architect) - **Approve Option A**  
**Reasoning:** REST maps well to our database structure. Pagination strategy is efficient for PostgreSQL. JSON:API response format supports future optimizations like cursor-based pagination.

✅ **Michael Rodriguez** (Security Expert) - **Approve Option A**  
**Reasoning:** REST is easier to secure and audit. Rate limiting is straightforward with FastAPI middleware. Error codes are clear for security monitoring.

✅ **Lars Björkman** (DevOps Lead) - **Approve Option A**  
**Reasoning:** REST endpoints are easier to cache (Nginx/Varnish), monitor (Prometheus), and load balance. Docker deployment is simpler with REST.

✅ **Takeshi Yamamoto** (Performance Engineer) - **Approve Option A**  
**Reasoning:** REST performs better for our use case. Offset pagination is fast with proper indexes. HTTP caching works excellently with REST.

✅ **João Silva** (Testing Lead) - **Approve Option A**  
**Reasoning:** REST endpoints are easier to test. FastAPI's TestClient works perfectly. Integration tests are straightforward.

❌ **Dr. Fatima Al-Mansouri** (Integration Architect) - **Reject (prefers Option C)**  
**Reasoning:** Suggest hybrid approach for future flexibility. However, acknowledges Option A is best for initial release. Can add GraphQL later if needed.

✅ **Marcus Chen** (Documentation Specialist) - **Approve Option A**  
**Reasoning:** OpenAPI/Swagger auto-generated docs are excellent. REST is easier to document and maintain. Client libraries are readily available.

---

## 📊 RESULT: **8/9 APPROVED** ✅

**Decision:** Implement **Option A - RESTful + JSON:API Standard**

---

## 🎯 IMPLEMENTATION PLAN

**Assigned to:** Elena Volkov (Backend Developer)  
**Timeline:** Week 4 (November 13-17, 2025)  
**Deliverables:**
1. Create base response schemas (PaginatedResponse, ErrorResponse)
2. Implement pagination helper functions
3. Create error code enum and exception classes
4. Setup rate limiting middleware
5. Document API standards in README.md

---

## 📝 NOTES

- Dr. Fatima's suggestion to keep GraphQL as future option is noted
- We can add GraphQL endpoint in v2 if client demand justifies it
- Option A allows fastest time to production (critical for project timeline)
- All team members agree on core principles even if one prefers hybrid

---

**Status:** ✅ APPROVED  
**Next Steps:** Proceed with Pydantic schema creation using approved standards
