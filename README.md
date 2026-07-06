# Student Assessment & Registration System (SARS) — Architecture Blueprint

This document houses the design rationale, pattern summaries, and architectural guarantees for SARS.

---

## Architecture Choices (Task 2.1 Summary)
SARS leverages a distributed **Microservices Architecture** to scale effectively to 50,000 concurrent users during critical results publication cycles. Core logic layers are strictly bound to independent deployment parameters to prevent resource-heavy traffic on the student viewing portals from degrading administrative workflows or authentication execution pipelines.

---

## SOLID Design Documentation (Task 2.3)

* **Single Responsibility Principle (SRP):** The `Student` class is strictly scoped to profile attribute tracking. It does not contain messaging or parsing configurations. Notification modifications remain decoupled from profile records updates.
* **Open/Closed Principle (OCP):** The `Enrollment` class allows custom extensions (e.g., `WaitlistedEnrollment`) without modifying the tested base source code structure.
* **Dependency Inversion Principle (DIP):** Low-level database storage classes depend entirely on the abstraction interface (`EnrollmentRepository`). The core student portal business rules are decouple from specific SQL dialect queries or ORM drivers.

---

## Observer Pattern Rationale (Task 2.3d)
The `MarksUpdateNotifier` architecture allows the Admin Panel to broadcast changes to any number of tracking extensions without hardcoding individual service references. By depending exclusively on the `MarksObserver` abstract contract, new tracking structures (e.g., SMS alerts or performance dashboard analytics) can be integrated or decommissioned at runtime without modifying the core Admin Panel logic.

---

## Redundancy and Fault Tolerance Strategy (Task 2.4)

### a. Database Tier Redundancy
To ensure zero data loss during high-traffic result announcements, a **Primary-Replica Database Replication Architecture** is implemented:
* **Data Replication:** All transactional writes execution data hitting the primary database instance are systematically replicated to secondary standby replica nodes.
* **Failover Orchestration:** When a primary server hardware crash occurs, health check daemons prompt automated failover routines, seamlessly promoting a healthy synchronized replica node to assume the primary role. Active write endpoints are dynamically mapped to the newly promoted primary instance, while current student read operations continue running uninterrupted across adjacent passive read replicas.

### b. Fault Isolation Framework
* **Isolation Attribute:** The microservices architecture achieves **Decoupled Fault Containment**.
* **Contrast with Monoliths:** In a monolithic architecture, shared resources like memory heaps mean a memory leak or crash in the Email module cascades and crashes the entire application process. In a microservices design, process execution spaces are entirely isolated.
* **Call-Site Resiliency Pattern:** The Student Portal protects itself at the call site using defensive programming patterns like **Circuit Breakers** combined with internal **Asynchronous Message Buffering (Try/Catch blocks over Message Queue publishing)**. If the Email service crashes, the portal stores the payload locally or skips the step, allowing students to access their marks without interruption.

### c. Synchronous Replication Trade-Offs & Analysis
* **Latency Profile:** Synchronous replication ensures zero data divergence at the cost of **higher write latency**, as a transaction cannot commit until both the primary and replica confirm the write to disk.
* **Crash Scenario Responses:**
  * *(i) Replica State:* The replica holds an exact, up-to-the-millisecond verified match of all acknowledged commits up to the exact moment of the primary instance crash.
  * *(ii) Student Visibility:* Students query parameters against the newly promoted replica will see completely consistent, accurate records with absolutely zero missing transactions or data drops.
  * *(iii) Database Administrator (DBA) Action:* Before restoring normal operations, the DBA must isolate the failed primary node, read and verify any un-replicated end-of-log states from its Write-Ahead Log (WAL), reconstruct the node as a secondary tracking replica, and re-establish the synchronized replication pipeline across the new cluster topology.