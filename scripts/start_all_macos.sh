#!/bin/bash

# 职航项目 - macOS一键启动所有服务脚本
# 支持: macOS (Intel & Apple Silicon)

set -e

echo "========================================"
echo "🚀 职航项目 - 一键启动所有服务 (macOS)"
echo "========================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 项目根目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# 检查Python虚拟环境
check_python_venv() {
    local venv_path="$1"
    if [ ! -d "$venv_path" ]; then
        echo -e "${RED}❌ Python虚拟环境不存在: $venv_path${NC}"
        return 1
    fi
    return 0
}

# 激活Python虚拟环境并安装依赖
activate_and_install() {
    local venv_path="$1"
    local project_path="$2"

    echo -e "\n${YELLOW}[INFO] 检查Python虚拟环境...${NC}"
    if check_python_venv "$venv_path"; then
        echo -e "${GREEN}✅ 虚拟环境已存在${NC}"

        # 激活虚拟环境
        source "$venv_path/bin/activate"
        echo -e "${GREEN}✅ 虚拟环境已激活${NC}"

        # 检查并安装依赖
        if [ -f "$project_path/requirements.txt" ]; then
            echo -e "${YELLOW}[INFO] 检查Python依赖...${NC}"
            pip install --quiet -r "$project_path/requirements.txt"
            echo -e "${GREEN}✅ Python依赖已安装${NC}"
        fi
    else
        echo -e "${YELLOW}[WARN] 虚拟环境不存在，正在创建...${NC}"
        python3 -m venv "$venv_path"
        source "$venv_path/bin/activate"

        if [ -f "$project_path/requirements.txt" ]; then
            pip install -r "$project_path/requirements.txt"
        fi
        echo -e "${GREEN}✅ 虚拟环境创建并安装依赖完成${NC}"
    fi
}

# 启动后端服务（后台运行）
start_backend() {
    local name="$1"
    local path="$2"
    local port="$3"
    local module="$4"

    echo -e "\n${YELLOW}[INFO] 启动 $name (端口: $port)...${NC}"

    cd "$path"

    # 检查端口是否已被占用
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}[WARN] 端口 $port 已被占用，跳过启动${NC}"
        return 0
    fi

    # 后台启动服务
    nohup python -m uvicorn "$module" --host 0.0.0.0 --port $port > "$path/server.log" 2>&1 &
    local pid=$!
    echo $pid > "$path/server.pid"

    # 等待服务启动
    sleep 3

    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${GREEN}✅ $name 启动成功 (PID: $pid, 端口: $port)${NC}"
    else
        echo -e "${RED}❌ $name 启动失败${NC}"
        cat "$path/server.log"
        return 1
    fi
}

# 启动前端服务（后台运行）
start_frontend() {
    local name="$1"
    local path="$2"
    local port="$3"

    echo -e "\n${YELLOW}[INFO] 启动 $name (端口: $port)...${NC}"

    cd "$path"

    # 检查端口是否已被占用
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}[WARN] 端口 $port 已被占用，跳过启动${NC}"
        return 0
    fi

    # 检查node_modules
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}[INFO] 安装前端依赖...${NC}"
        npm install
    fi

    # 后台启动服务
    nohup npm run dev -- --port $port > "$path/frontend.log" 2>&1 &
    local pid=$!
    echo $pid > "$path/frontend.pid"

    # 等待服务启动
    sleep 5

    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${GREEN}✅ $name 启动成功 (PID: $pid, 端口: $port)${NC}"
    else
        echo -e "${RED}❌ $name 启动失败${NC}"
        cat "$path/frontend.log"
        return 1
    fi
}

# 主流程
main() {
    echo -e "\n${GREEN}========================================${NC}"
    echo -e "${GREEN}开始启动职航项目所有服务...${NC}"
    echo -e "${GREEN}========================================${NC}\n"

    # 1. 启动API网关
    start_backend "API Gateway" \
        "$PROJECT_ROOT/apps/api-gateway" \
        8080 \
        "app.main:app"

    # 2. 启动面试官后端
    activate_and_install \
        "$PROJECT_ROOT/apps/zhihang-agent-interview/interview-backend/venv" \
        "$PROJECT_ROOT/apps/zhihang-agent-interview/interview-backend"

    start_backend "Interview Backend" \
        "$PROJECT_ROOT/apps/zhihang-agent-interview/interview-backend" \
        8000 \
        "app.main:app"

    # 3. 启动Admin后端 (Java Spring Boot)
    echo -e "\n${YELLOW}[INFO] 启动 Admin Backend (端口: 8090)...${NC}"

    # 检查端口是否已被占用
    if lsof -Pi :8090 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}[WARN] 端口 8090 已被占用，跳过启动${NC}"
    else
        # 检查Java是否安装
        if ! command -v java &> /dev/null; then
            echo -e "${RED}❌ Java未安装！请安装JDK 17或更高版本${NC}"
            exit 1
        fi

        # 构建Admin后端
        ADMIN_PATH="$PROJECT_ROOT/apps/web-admin/zhihagn-admin/zhihangManager"
        cd "$ADMIN_PATH"

        echo -e "${YELLOW}[INFO] 构建 Admin Backend (这可能需要几分钟)...${NC}"
        if [ -f "./mvnw" ]; then
            ./mvnw clean package -DskipTests
        else
            mvn clean package -DskipTests
        fi

        if [ $? -ne 0 ]; then
            echo -e "${RED}❌ Maven构建失败！${NC}"
            exit 1
        fi

        # 后台启动Java应用
        nohup java -jar target/zhihangManager-0.0.1-SNAPSHOT.jar > "$ADMIN_PATH/server.log" 2>&1 &
        local pid=$!
        echo $pid > "$ADMIN_PATH/server.pid"

        sleep 5

        if lsof -Pi :8090 -sTCP:LISTEN -t >/dev/null 2>&1; then
            echo -e "${GREEN}✅ Admin Backend 启动成功 (PID: $pid, 端口: 8090)${NC}"
        else
            echo -e "${RED}❌ Admin Backend 启动失败${NC}"
            cat "$ADMIN_PATH/server.log"
            exit 1
        fi
        cd "$PROJECT_ROOT"
    fi

    # 4. 启动求职者端前端
    start_frontend "Job Seeker Frontend" \
        "$PROJECT_ROOT/apps/web-jobseeker" \
        5173

    # 5. 启动HR端前端
    start_frontend "HR Frontend" \
        "$PROJECT_ROOT/apps/web-hr" \
        5175

    # 6. 启动面试官前端
    start_frontend "Interview Frontend" \
        "$PROJECT_ROOT/apps/zhihang-agent-interview/interview-frontend" \
        3001

    # 7. 启动管理端前端
    echo -e "\n${YELLOW}[INFO] 启动 Admin Frontend (端口: 3000)...${NC}"

    ADMIN_FRONTEND_PATH="$PROJECT_ROOT/apps/web-admin/zhihagn-admin/zhihang-admin"
    cd "$ADMIN_FRONTEND_PATH"

    # 清理旧的node_modules以避免平台不匹配问题
    if [ -d "node_modules" ]; then
        echo -e "${YELLOW}[INFO] 清理旧的 node_modules (修复平台不匹配)...${NC}"
        rm -rf node_modules
    fi

    echo -e "${YELLOW}[INFO] 为macOS重新安装依赖...${NC}"
    npm install
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ 依赖安装失败！${NC}"
        exit 1
    fi

    # 检查端口是否已被占用
    if lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}[WARN] 端口 3000 已被占用，跳过启动${NC}"
    else
        # 后台启动服务
        nohup npm run dev -- --port 3000 > "$ADMIN_FRONTEND_PATH/frontend.log" 2>&1 &
        local pid=$!
        echo $pid > "$ADMIN_FRONTEND_PATH/frontend.pid"

        sleep 5

        if lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null 2>&1; then
            echo -e "${GREEN}✅ Admin Frontend 启动成功 (PID: $pid, 端口: 3000)${NC}"
        else
            echo -e "${RED} Admin Frontend 启动失败${NC}"
            cat "$ADMIN_FRONTEND_PATH/frontend.log"
            exit 1
        fi
    fi
    cd "$PROJECT_ROOT"

    echo -e "\n${GREEN}========================================${NC}"
    echo -e "${GREEN}✅ 所有服务启动完成！${NC}"
    echo -e "${GREEN}========================================${NC}\n"

    echo -e "${YELLOW}服务访问地址：${NC}"
    echo -e "   API网关:      http://localhost:8080"
    echo -e "   Swagger文档:  http://localhost:8080/docs"
    echo -e ""
    echo -e "   Interview后端: http://localhost:8000"
    echo -e "   Swagger文档:   http://localhost:8000/docs"
    echo -e ""
    echo -e "   求职者端:     http://localhost:5173"
    echo -e "   HR端:         http://localhost:5175"
    echo -e "   面试官端:     http://localhost:3001"
    echo -e "   Admin后端:    http://localhost:8090"
    echo -e "   Admin前端:    http://localhost:3000"
    echo -e ""
    echo -e "${YELLOW}查看日志：${NC}"
    echo -e "  tail -f apps/*/server.log"
    echo -e "  tail -f apps/*/frontend.log"
    echo -e ""
    echo -e "${YELLOW}停止服务：${NC}"
    echo -e "  ./scripts/stop_all_macos.sh"
    echo -e ""
}

# 执行主流程
main
