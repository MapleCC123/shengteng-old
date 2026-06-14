FROM eclipse-temurin:17-jre

# 将打包好的 jar 复制到镜像中（默认由 pipeline 将 target/*.jar 复制到构建上下文）
ARG JAR_FILE=target/ElderlyCompanions-0.0.1-SNAPSHOT.jar
COPY ${JAR_FILE} /app.jar

EXPOSE 8080
VOLUME /tmp

ENTRYPOINT ["java","-jar","/app.jar"]

