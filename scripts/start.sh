#!/bin/bash
# ============================================
# AI OS Production Start Script
# ============================================
# Usage: ./scripts/start.sh [--dev|--prod]
#   --dev:  Development mode (reload enabled)
#   --prod: Production mode (reload disabled)
# ============================================

set -e

# === COLORS ===
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# === CONFIGURATION ===
MODE="${1:---dev}"
WORKERS=${WORKERS:-4}
LOG_LEVEL=${LOG_LEVEL:-info}

# === FUNCTIONS ===
log_info() {
    echo -e "${GREEN}✅${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}⚠️${NC} $1"
}

log_error() {
    echo -e "${RED}❌${NC} $1"
}

log_step() {
    echo -e "${BLUE}▶${NC} $1"
}

# === CHECK ENVIRONMENT ===
check_python() {
    if ! command -v python &> /dev/null; then
        log_error "Python not found"
        exit 1
    fi
}

check_uvicorn() {
    if ! command -v uvicorn &> /dev/null; then
        log_warn "uvicorn not found, installing..."
        pip install uvicorn
    fi
}

check_redis() {
    if ! docker ps --format '{{.Names}}' | grep -q "redis-aios"; then
        log_warn "Redis not running, starting..."
        docker run -d --name redis-aios -p 6379:6379 --restart unless-stopped redis:7-alpine 2>/dev/null || {
            log_warn "Redis already exists, starting existing container..."
            docker start redis-aios 2>/dev/null || log_error "Failed to start Redis"
        }
    else
        log_info "Redis is running"
    fi
}

check_rabbitmq() {
    if ! docker ps --format '{{.Names}}' | grep -q "rabbitmq-aios"; then
        log_warn "RabbitMQ not running, starting..."
        docker run -d --name rabbitmq-aios -p 5672:5672 -p 15672:15672 -e RABBITMQ_DEFAULT_USER=admin -e RABBITMQ_DEFAULT_PASS=rabbitmqpass --restart unless-stopped rabbitmq:3-management-alpine 2>/dev/null || {
            log_warn "RabbitMQ already exists, starting existing container..."
            docker start rabbitmq-aios 2>/dev/null || log_error "Failed to start RabbitMQ"
        }
    else
        log_info "RabbitMQ is running"
    fi
}

check_minio() {
    if ! docker ps --format '{{.Names}}' | grep -q "minio-aios"; then
        log_warn "MinIO not running, starting..."
        docker run -d --name minio-aios -p 9000:9000 -p 9001:9001 -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin --restart unless-stopped minio/minio server /data --console-address ":9001" 2>/dev/null || {
            log_warn "MinIO already exists, starting existing container..."
            docker start minio-aios 2>/dev/null || log_error "Failed to start MinIO"
        }
    else
        log_info "MinIO is running"
    fi
}

check_qdrant() {
    if ! docker ps --format '{{.Names}}' | grep -q "chapter5-qdrant"; then
        log_warn "Qdrant not running, starting..."
        docker run -d --name chapter5-qdrant -p 6333:6333 -p 6334:6334 --restart unless-stopped qdrant/qdrant:v1.15.4 2>/dev/null || {
            log_warn "Qdrant already exists, starting existing container..."
            docker start chapter5-qdrant 2>/dev/null || log_error "Failed to start Qdrant"
        }
    else
        log_info "Qdrant is running"
    fi
}

check_docker() {
    if ! command -v docker &> /dev/null; then
        log_warn "Docker not found, skipping infrastructure checks"
        return 1
    fi
    
    if ! docker info &> /dev/null; then
        log_warn "Docker not running, skipping infrastructure checks"
        return 1
    fi
    
    return 0
}

start_service() {
    local name=$1
    local module=$2
    local port=$3
    local reload_flag=""
    
    if [ "$MODE" = "--dev" ]; then
        reload_flag="--reload --reload-dir src"
        log_step "Starting $name on port $port (dev mode)..."
    else
        log_step "Starting $name on port $port (prod mode)..."
    fi
    
    # Build command
    local cmd="uvicorn $module:app --host 0.0.0.0 --port $port --log-level $LOG_LEVEL"
    
    if [ "$MODE" = "--dev" ]; then
        cmd="$cmd --reload --reload-dir src"
    else
        cmd="$cmd --workers $WORKERS"
    fi
    
    # Run in background
    eval "$cmd &"
    echo $!
}

# === PRINT HEADER ===
print_header() {
    echo ""
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║                    🚀 AI OS PRODUCTION                        ║"
    echo "╠════════════════════════════════════════════════════════════════╣"
    echo "║  Mode: $MODE                                                      ║"
    echo "║  Workers: $WORKERS                                                ║"
    echo "║  Log Level: $LOG_LEVEL                                            ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
}

# === START INFRASTRUCTURE ===
start_infrastructure() {
    log_step "Starting Infrastructure..."
    
    if check_docker; then
        check_redis
        check_rabbitmq
        check_minio
        check_qdrant
        log_info "All infrastructure services started"
    else
        log_warn "Skipping infrastructure checks"
    fi
    
    echo ""
}

# === START SERVICES ===
start_services() {
    log_step "Starting AI OS Services..."
    echo ""
    
    local pids=()
    
    # 1. Orchestrator (Port 8000)
    pids+=($(start_service "Orchestrator" "src.agents.orchestrator.main" 8000))
    sleep 2
    
    # 2. RAG (Port 8001)
    pids+=($(start_service "RAG" "src.agents.rag.main" 8001))
    
    # 3. Research (Port 8002)
    pids+=($(start_service "Research" "src.agents.research.main" 8002))
    
    # 4. File Service (Port 8003)
    pids+=($(start_service "File Service" "src.services.file_service.main" 8003))
    
    # 5. Writer Agent (Port 8004)
    pids+=($(start_service "Writer" "src.agents.writer.main" 8004))
    
    # 6. Data Agent (Port 8005)
    pids+=($(start_service "Data" "src.agents.data.main" 8005))
    
    # 7. Eval Agent (Port 8006)
    pids+=($(start_service "Eval" "src.agents.eval.main" 8006))
    
    # 8. Gateway (Port 8080) - Start last
    sleep 3
    pids+=($(start_service "Gateway" "src.gateway.main" 8080))
    
    echo ""
    echo "$pids"
}

# === PRINT SERVICES ===
print_services() {
    echo "✅ Services started!"
    echo ""
    echo "📡 Services:"
    echo "  - Gateway:      http://localhost:8080"
    echo "  - Orchestrator: http://localhost:8000"
    echo "  - RAG:          http://localhost:8001"
    echo "  - Research:     http://localhost:8002"
    echo "  - File Service: http://localhost:8003"
    echo "  - Writer:       http://localhost:8004"
    echo "  - Data:         http://localhost:8005"
    echo "  - Eval:         http://localhost:8006"
    echo ""
    echo "📖 Docs:"
    echo "  - Gateway:      http://localhost:8080/docs"
    echo "  - Orchestrator: http://localhost:8000/docs"
    echo "  - RAG:          http://localhost:8001/docs"
    echo "  - Research:     http://localhost:8002/docs"
    echo "  - File Service: http://localhost:8003/docs"
    echo ""
    echo "🛢️  Infrastructure:"
    echo "  - MinIO S3:     http://localhost:9001 (minioadmin / minioadmin)"
    echo "  - RabbitMQ:     http://localhost:15672 (admin / rabbitmqpass)"
    echo ""
    echo "🛑 Press Ctrl+C to stop all services"
}

# === WAIT FOR SIGNAL ===
wait_for_signal() {
    local pids=("$@")
    
    # Trap Ctrl+C
    trap "echo ''; log_step 'Stopping services...'; kill ${pids[*]} 2>/dev/null; log_info 'Done'; exit" INT TERM
    
    # Wait for all processes
    wait
}

# === MAIN ===
main() {
    print_header
    
    # Check environment
    check_python
    check_uvicorn
    
    # Start infrastructure
    start_infrastructure
    
    # Start services
    pids=($(start_services))
    
    # Print services info
    print_services
    
    # Wait for signal
    wait_for_signal "${pids[@]}"
}

# Run main
main