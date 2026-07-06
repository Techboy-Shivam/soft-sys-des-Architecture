import threading
import time

class DatabaseConnection:
    """
    Thread-Safe Singleton Implementation using Double-Checked Locking Pattern.
    """
    _instance = None
    _lock = threading.Lock()  # Explicit lock allocation to avoid thread race conditions

    def __new__(cls):
        # Naive lazy initialization without locking produces multiple instances under concurrent access
        # because multiple threads could evaluate 'if cls._instance is None' simultaneously,
        # passing the conditional check before any instance has been successfully bound to memory.
        
        if cls._instance is None:  # First Check (Optimized to avoid lock acquisition overhead if initialized)
            with cls._lock:        # Acquire thread synchronization lock safely
                if cls._instance is None:  # Second Check (Guarantees safety under simultaneous racing threads)
                    print("[System Logs] Establishing the single shared database connection pool...")
                    cls._instance = super(DatabaseConnection, cls).__new__(cls)
                    cls._instance._connection_string = "postgresql://db_user:secure_pass@sars-cluster:5432/sars_db"
        return cls._instance

    def get_connection(self):
        """Exposes the shared connection object access method."""
        return self._instance._connection_string


# Multi-threaded Verification Check Execution Block
def worker_thread_task():
    db = DatabaseConnection()
    # Print the memory identifier to verify all parallel threads share the same instance address
    print(f"Thread access complete. Thread Instance Memory ID Ref: {id(db)}")

if __name__ == "__main__":
    print("--- Simulating Highly Concurrent Multi-Threaded Connection Pool Initialization ---")
    threads = []
    for i in range(5):
        t = threading.Thread(target=worker_thread_task)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()