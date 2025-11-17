Microservices Flask System (Work in Progress)
---------------------------------------------

This project is a Python-based microservices system built with:

- Ansible-Network (Flask)
- Weather-Service (Flask microservice)
- Lighting-Service (Flask microservice)
- Docker Compose orchestration
- Volume-mounted logging
- Health checks
- HTTP-based service-to-service communication

The Ansible-Network acts as the single entry point for clients.
Requests are routed to the correct microservice based on the URL path.


Project Structure
-----------------
/Ansible-Server
    app.py
    requirements.txt
    Dockerfile
/Weather-Service
    app.py
    requirements.txt
    Dockerfile
/Lighting-Service
    app.py
    requirements.txt
    Dockerfile
/docker-compose.yml
/README.txt
/logs/


How to Run
----------
1. Install Docker + Docker Compose.
2. Clone the project.
3. Run:

    docker compose up --build

4. Access the system:

    API Gateway:              http://localhost:8080/
    Weather health:           http://localhost:8080/weather/health
    Lighting health:          http://localhost:8080/lighting/health

Logs appear under:

    logs/api-gateway/
    logs/weather/
    logs/lighting/


Making Code Changes
-------------------
If you modify any service code:

    docker compose up --build

Or rebuild and restart only the changed a service:

    docker compose restart {service-container-name}



Features (Current)
------------------
- Python API Gateway
- Gateway is also capable of sending automated email alerts based on messages received from other microservices in the system
- Two Flask microservices
   * One to control weather checks and sending alerts to the ANSIBLE if the weather is below freezing
   * One is to control the household lighting
- Routing via HTTP from gateway to each microservice
- Background tasks in Weather-Service
- Fault-tolerant HTTP requests
- Docker healthchecks
- Volume-mounted logs
- Hot reload via container restart


Planned (Work in Progress)
--------------------------
- Additional microservices as features are added to the network
- JWT authentication between services
- Graceful service restarts
- Kubernetes manifests
- Service discovery layer