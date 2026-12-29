#!/bin/bash

# 职航项目 - Linux一键关闭所有服务脚本
# 支持: Ubuntu, CentOS, Debian等主流Linux发行版

set -e

echo "========================================"
echo " 职航项目 - 一键关闭所有服务 (Linux)"
echo "========================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 项目根目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# 停止指定端口的服务
stop_port() {
    local port="$1"
    local name="$2"
    
    echo -e "\n${YELLOW}[INFO] 停止 $name (端口: $port)...${NC}"
    
    # 查找占用端口的进程
    local pid=$(netstat -tuln | grep ":$port " | awk '{print $7}' | cut -d'/' -f1)
    
    if [ -z "$pid" ]; then
        echo -e "${GREEN}✅ 端口 $port 未被占用${NC}"
        return 0
    fi
    
    # 杀死进程
    kill -9 $pid 2>/dev/null || true
    
    # 等待进程完全停止
    sleep 1
    
    # 验证是否已停止
    if netstat -tuln | grep -q ":$port "; then
        echo -e "${RED}❌ 无法停止端口 $port 的服务${NC}"
        return 1
    else
        echo -e "${GREEN}✅ $name 已停止 (PID: $pid)${NC}"
        return 0
    fi
}

# 清理PID文件
cleanup_pid_files() {
    echo -e "\n${YELLOW}[INFO] 清理PID文件...${NC}"
    
    find "$PROJECT_ROOT/apps" -name "*.pid" -type f -delete 2>/dev/null || true
    
    echo -e "${GREEN}✅ PID文件已清理${NC}"
}

# 主流程
main() {
    echo -e "\n${GREEN}========================================${NC}"
    echo -e "${GREEN}开始停止职航项目所有服务...${NC}"
    echo -e "${GREEN}========================================${NC}\n"
    
    # 1. 停止前端服务
    stop_port 5173 "Job Seeker Frontend"
    stop_port 5175 "HR Frontend"
    stop_port 3001 "Interview Frontend"
    stop_port 3000 "Admin Frontend"

    # 2. 停止后端服务
    stop_port 8080 "API Gateway"
    stop_port 8000 "Interview Backend"
    stop_port 8090 "Admin Backend"
    
    # 3. 清理PID文件
    cleanup_pid_files
    
    echo -e "\n${GREEN}========================================${NC}"
    echo -e "${GREEN}✅ 所有服务已停止！${NC}"
    echo -e "${GREEN}========================================${NC}\n"
    
    echo -e "${YELLOW}提示：${NC}"
    echo -e "  • 如果某些端口仍然被占用，请手动检查："
    echo -e "    netstat -tuln | grep <端口号>"
    echo -e ""
    echo -e "  • 启动服务："
    echo -e "    ./scripts/start_all_linux.sh"
    echo -e ""
}

# 执行主流程
main
