
Safe Code Executor (Python + Docker):

A simple and secure API that runs Python code inside a Docker container.
This project demonstrates how to safely execute untrusted code using Docker isolation, timeouts, memory limits, and no-network rules.

 How to Run the Project:

1. Install Python dependencies
pip install flask

2. Start Docker Desktop

Docker must be running.

Run with Docker (recommended for demo):

Build and start (this container uses the host Docker daemon; only use locally):
docker-compose up --build

Or build & run manually:
  docker build -t safe-executor-api .
  docker run -p 5050:5050 safe-executor
This is convenient for testing, but DO NOT run this on an untrusted or public host.

3. Start the Flask API
python app.py

Your API will be available at:

POST http://localhost:5050/run

 Example API Calls (PowerShell):
Run simple code:
$body = @{ code = 'print("Hello World")' } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5050/run -Method Post -Body $body -ContentType "application/json"

Timeout test:
$body = @{ code = "while True:`n    pass" } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5050/run -Method Post -Body $body -ContentType "application/json"

Network block test:
$body = @{ code = "import requests`nrequests.get('http://google.com')" } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5050/run -Method Post -Body $body -ContentType "application/json"

Memory limit test:
$body = @{ code = "x = 'a' * 1000000000" } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5050/run -Method Post -Body $body -ContentType "application/json"

 Process Documentation:
1. Home page:
run the python code using redirect to host http://localhost:5050/run:
"python app.py"
![home page](screenshot/home_page.png)

2. Normal Code Execution:
I tested the basic API with a simple print statement.
This confirmed the API and Docker container are working.
![Normal Output](screenshots/normal_output.png)

3. Timeout Protection:
Tested with an infinite loop.  
The system correctly returned:
"Execution timed out after 10 seconds"
![Timeout Error](screenshots/timeout_error.png)

4. Memory Limit Test:
I ran code that allocates a huge string.
The Docker container was killed due to memory limit.
![Memory Error](screenshots/memory_error.png)

5. Network blocking Test:
I ran code that allocates a huge string.
The error was:
 "[error -3]:Tempory failure in name resolution"
![Network Blocking](screenshot/network_blocking.png)

6. Read-Only Filesystem Test:
After enabling `--read-only`, writing to /tmp failed.
The error was:
"OSError: [Errno 30] Read-only file system"
![Read-Only Error](screenshots/readonly_error.png)

7. etc/pass Test:
Code tested
with open("/etc/passwd") as f:
    print(f.read())
output:    
"root:x:0:0:root:/root:/bin/bash"
![etc/pass](screenshots/etc_pass.png)

8. temp_test:
Code tested
with open("/tmp/test.txt", "w") as f:
    f.write("hacked!")
output:
"WRITE SUCCESS"
![temp_test](screenshots/temp_test.png)

Security Features Implemented:
>10-second execution timeout

Prevents infinite loops (e.g., while True).

> Memory limit (--memory=128m)

Stops huge memory usage.

> Network disabled (--network none)

Blocks internet requests.

> Read-only filesystem (--read-only)

Prevents writing inside container.

> Code length validation

Maximum 5000 characters per request.

Docker Security Experiments:
Experiment 1 — Reading /etc/passwd

Works because the container can read its own filesystem.

Experiment 2 — Writing to /tmp/test.txt

Works before enabling --read-only.

Experiment 3 — Writing with --read-only

Fails with:

OSError: [Errno 30] Read-only file system

What I Learned:

Docker isolates the host, but not everything inside the container.

You must manually enable security restrictions.

Timeout, memory limits, and read-only mode greatly increase safety.

Running untrusted code is dangerous unless properly sandboxed.

Simple HTML UI Included

See the index.html file in this project.