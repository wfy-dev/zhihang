# 构建阶段
FROM node:20-slim AS build
WORKDIR /app

# 启用 pnpm
RUN corepack enable && corepack prepare pnpm@9.1.0 --activate

# 为了利用缓存，先拷贝 package.json 和 lock 文件
COPY package.json pnpm-lock.yaml* ./

# 设置国内 npm 镜像加速并安装依赖
RUN pnpm config set registry https://registry.npmmirror.com/
RUN pnpm install --frozen-lockfile || pnpm install

# 拷贝其余代码并执行打包
COPY . .
RUN pnpm run build

# 运行阶段
FROM nginx:alpine

# 将构建输出文件复制到 Nginx 默认的 html 目录
COPY --from=build /app/dist /usr/share/nginx/html

# 覆盖默认的 Nginx 配置，使其支持 Vue Router 的 History 模式
RUN echo 'server { \
    listen 80; \
    location / { \
        root /usr/share/nginx/html; \
        index index.html; \
        try_files $uri $uri/ /index.html; \
    } \
    location /api/ { \
        proxy_pass http://zhihang-manager:8090; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; \
    } \
    location /ws/ { \
        proxy_pass http://zhihang-manager:8090; \
        proxy_http_version 1.1; \
        proxy_set_header Upgrade $http_upgrade; \
        proxy_set_header Connection "upgrade"; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; \
    } \
}' > /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
