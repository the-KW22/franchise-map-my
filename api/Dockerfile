# Multi-stage build: compile with a JDK, run on a JRE. Build context is this folder (api/).
FROM eclipse-temurin:25-jdk AS build
WORKDIR /app
COPY .mvn .mvn
COPY mvnw pom.xml ./
RUN sed -i 's/\r$//' mvnw && chmod +x mvnw && ./mvnw -q dependency:go-offline
COPY src src
RUN ./mvnw -q -DskipTests package && mv target/api-*-SNAPSHOT.jar app.jar

FROM eclipse-temurin:25-jre
WORKDIR /app
RUN useradd --system --no-create-home app
COPY --from=build /app/app.jar app.jar
USER app
EXPOSE 8080
# Render free has 512 MB: small heap, single-threaded GC, headroom for metaspace and threads.
# Set DATABASE_URL (jdbc:postgresql://...), DATABASE_USER, DATABASE_PASSWORD and CORS_ALLOWED_ORIGINS as secrets on the host.
ENV JAVA_TOOL_OPTIONS="-Xmx256m -XX:+UseSerialGC -XX:MaxMetaspaceSize=128m -Xss512k"
ENTRYPOINT ["java", "-jar", "app.jar"]
