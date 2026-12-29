# 第一阶段：构建
FROM maven:3.8.5-openjdk-17-slim AS build
WORKDIR /app

# 为了使用缓存，先复制 pom.xml 下载依赖
COPY pom.xml .
# 尝试预下载依赖
RUN mvn dependency:go-offline -B || true

# 复制源代码并构建
COPY src ./src
# 打包并跳过测试
RUN mvn clean package -DskipTests

# 第二阶段：运行
FROM eclipse-temurin:17-jre-alpine
WORKDIR /app

# 设置国内源加速 apk
RUN sed -i 's/dl-cdn.alpinelinux.org/mirrors.aliyun.com/g' /etc/apk/repositories
# 安装 tzdata 以配置时区
RUN apk add --no-cache tzdata
ENV TZ=Asia/Shanghai

# 从构建阶段复制打包好的 jar 文件
COPY --from=build /app/target/*.jar app.jar

# 暴露 Spring Boot 端口
EXPOSE 8090

# 启动命令
ENTRYPOINT ["java", "-Djava.security.egd=file:/dev/./urandom", "-jar", "app.jar"]
