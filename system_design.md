# Part 2 — Software System Design: Architecture and Scalability

## Task 2.1 — Requirements and Architecture Choice

### a. Requirements Analysis
#### Functional Requirements
1. **Authentication:** Users (Students, Admins, Faculty) must be able to securely register, log in, and manage their sessions.
2. **Student Portal Actions:** Students must be able to view their examination marks and enroll in courses.
3. **Admin Panel Control:** Administrative users must be able to manage student records, course information, and faculty updates.

#### Non-Functional Requirements
1. **High Availability:** The system must maintain 99.9% uptime during peak examination result publication hours. 
   * *Primary Design Principle:* **Availability**
2. **Scalability (High Concurrent Load):** The system must smoothly handle up to 50,000 concurrent users without performance degradation.
   * *Primary Design Principle:* **Scalability**
3. **Data Security:** All user credentials and sensitive grade data must be encrypted in transit (TLS/HTTPS) and at rest.
   * *Primary Design Principle:* **Security**

---

### b. Architectural Comparison & Recommendation

| Dimension | Monolithic Architecture | Microservices Architecture |
| :--- | :--- | :--- |
| **Independent Deployment** | Low; the entire application must be redeployed as a single unit for any minor update. | High; each service (Auth, Student, Admin) can be deployed independently without downtime. |
| **Fault Isolation** | Poor; a memory leak or crash in the Email service can crash the entire system. | Excellent; if the Email service crashes, the Student Portal continues to run unaffected. |
| **Management Complexity** | Low to Moderate; easy to develop, test, and deploy initially with a single codebase. | High; requires robust CI/CD, service discovery, container orchestration, and monitoring. |

#### Recommendation for SARS
For a scale of 50,000 concurrent users during peak traffic, a **Microservices Architecture** is strongly recommended. During results day, the `Student Portal` will face massive load while the `Admin Panel` remains lightly used; a microservice approach allows us to horizontally scale only the heavily targeted service independently. This prevents a failure in any auxiliary service (like email notifications) from taking down the core grading portal, achieving superior fault isolation and cost efficiency.

---

## Task 2.2 — High-Level Design

### a. Component Identification
1. **Authentication Service:** Responsible for verifying user identities, issuing session tokens (JWT), and enforcing RBAC. Exposes a **REST API** interface.
2. **Student Portal Service:** Handles course viewing, registration, and marks lookup. Exposes a **REST API** interface.
3. **Admin Panel Service:** Handles management of faculty, student onboarding, and grade updates. Exposes a **REST API** interface.
4. **Notification Service:** Asynchronously dispatches emails/SMS alerts. Exposes an **Asynchronous Message Queue / Event-Driven Interface** (e.g., RabbitMQ/Kafka consumer).

---

### b. Layered Architecture (Student Portal Module)
1. **Presentation Layer (UI/API Gateways):**
   * *Responsibility:* Receives raw HTTP requests from user browsers, handles request formatting, and returns JSON payloads.
   * *Data Flow:* Receives HTTP Requests $\rightarrow$ passes structured DTOs (Data Transfer Objects) to the Business Layer; receives domain entities/response objects $\rightarrow$ transforms them into JSON/HTTP Responses.
2. **Business Logic Layer (Services):**
   * *Responsibility:* Validates business rules (e.g., checking if a student is eligible to enroll or if the enrollment window is open).
   * *Data Flow:* Receives DTOs from the Presentation Layer $\rightarrow$ invokes queries/updates via the Data Access Layer; receives raw entities $\rightarrow$ applies rules and passes computed results back up.
3. **Data Access Layer (Repository):**
   * *Responsibility:* Direct communication with the underlying database using raw SQL or an ORM.
   * *Data Flow:* Receives persistence models or query parameters from the Business Layer $\rightarrow$ executes database queries; maps database result sets into clean domain objects and passes them back up.

---

### c. Scaling & Load Balancing Strategy
* **Scaling Choice:** **Horizontal Scaling** must be used for the web servers. Vertical scaling hits a strict physical hardware ceiling and introduces a single point of failure. Horizontal scaling allows us to deploy multiple low-cost application server instances behind a load balancer to accommodate 50,000 concurrent users.
* **Load-Balancing Algorithm:** The **Least Connections** algorithm is highly suitable for this scenario. Unlike simple Round-Robin, Least Connections routes incoming user requests to the server with the lowest current active request count. Because student portal activities vary wildly in resource intensity (e.g., viewing a simple text page vs executing heavy database marks queries), this ensures optimal load distribution across instances without bottlenecking a single server.

---

### d. Elasticity Analysis
**Elasticity** allows the infrastructure to scale dynamically based on real-time metrics (like CPU usage or concurrent request thresholds). During semester breaks or off-peak periods, an Auto-Scaling Group will automatically de-provision unnecessary server instances, shrinking the cluster down to a baseline safe minimum to save cloud infrastructure costs. Conversely, when traffic surges on examination result publication days, the system automatically spins up additional web server instances and adds them to the load balancer pool, ensuring performance without requiring manual human intervention.

---

### e. Distributed Session Management Problem
* **Name of the Problem:** **Session Helplessness / Disjointed Session State** (commonly caused by non-sticky routing in stateful clusters).

#### Strategy 1: Load Balancer Modification (Sticky Sessions / Session Affinity)
* *Description:* Configure the load balancer to route a specific student's subsequent requests exclusively to the server that handled their initial login (e.g., using a hashed client IP or an injected tracking cookie).
* *Trade-off:* **Impacts Load Distribution.** If a huge block of users with similar IP ranges are routed to the same server, it leads to severe load imbalance ("hot spotting"), leaving some servers overwhelmed while others sit completely idle.

#### Strategy 2: Storage Modification (Centralized Shared Session Store)
* *Description:* Extract session data entirely out of the application web servers and store it in a centralized, high-performance, in-memory cache system like Redis or Memcached accessible by all web servers.
* *Trade-off:* **Introduces Network Overhead and Infrastructure Cost.** Every incoming web request now requires an extra network round-trip from the web server to the shared cache store to retrieve session data, increasing latency slightly and adding another infrastructure component to maintain.