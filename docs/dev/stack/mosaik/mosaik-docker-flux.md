# Ergo Mosaik: Build, dockerize and deploy

The [Mosaik tutorial project](https://github.com/MrStahlfelge/mosaik-tutorial-series) is a Spring Boot application. You can run its executable JAR directly or package it in a container. The examples below use the tutorial's [build settings](https://github.com/MrStahlfelge/mosaik-tutorial-series/blob/f9adab39d0c04028ba96161ea6c6e146e2849a6c/build.gradle.kts), including Spring Boot 2.7.1. Review dependencies and deployment settings before exposing a service publicly.

## Building the jar

From the project root, use the included Gradle wrapper to build the executable JAR. Use a JDK compatible with the project's [Gradle version](https://github.com/MrStahlfelge/mosaik-tutorial-series/blob/f9adab39d0c04028ba96161ea6c6e146e2849a6c/gradle/wrapper/gradle-wrapper.properties).

```bash
./gradlew bootJar
java -jar build/libs/mosaikapp-0.0.1-SNAPSHOT.jar
```

On Windows, run `gradlew.bat bootJar`. The JAR name combines the [project name](https://github.com/MrStahlfelge/mosaik-tutorial-series/blob/f9adab39d0c04028ba96161ea6c6e146e2849a6c/settings.gradle.kts) and version. If you change either, check `build/libs` and update the command and container image accordingly. The example [listens on port 8080](https://github.com/MrStahlfelge/mosaik-tutorial-series/blob/f9adab39d0c04028ba96161ea6c6e146e2849a6c/src/main/resources/application.properties). Stop the local process before testing a container on the same port.

## Dockerizing the jar

The repository includes a lowercase [`dockerfile`](https://github.com/MrStahlfelge/mosaik-tutorial-series/blob/f9adab39d0c04028ba96161ea6c6e146e2849a6c/dockerfile) beside `gradlew` and `build.gradle.kts`. Build the JAR first. The image copies it from the build context.

```dockerfile
# syntax=docker/dockerfile:1

FROM eclipse-temurin:17-jdk-jammy
COPY build/libs/mosaikapp-0.0.1-SNAPSHOT.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java","-jar","/app.jar"]
```

The [Eclipse Temurin image](https://hub.docker.com/_/eclipse-temurin) provides Java 17. The entry point runs the JAR. `EXPOSE` documents the container port. Use `-p` when starting the container to publish that port on the host.

```bash
docker build -f dockerfile -t mosaikappexample:latest .
docker run --rm -p 127.0.0.1:8080:8080 mosaikappexample:latest
```

The final `.` makes the repository root the build context. `-f dockerfile` selects the file with its exact case. The run command binds the published port to the host's loopback address for local testing.

## Deploy on Flux

The following settings describe how the tutorial maps to a container host. Use the current [Flux documentation](https://docs.runonflux.io/) for registration, resource requirements and pricing. Publish your image to a registry accessible to the host, with a versioned tag or digest.

### Step 1

#### App name

Choose a public name and confirm the URL clients will use. Replace any hard-coded `127.0.0.1:8080` callback URLs in the application with the public endpoint before building the deployment image.

#### Owner / Zel ID

The original tutorial used a Zel ID for ownership. Follow the current registration form for the required owner identifier.

### Step 2

#### Run command

Keep the image entry point unless you need to supply a different startup command.

### Step 3

#### Public port

Choose an available port supported by your host. It can differ from the port inside the container.

#### Domains

Map the public hostname to the running service and verify that the client can reach it over HTTPS.

#### Private ports

Route requests to container port `8080` for the tutorial configuration.

### Step 4

#### Instances

Set the replica count according to availability needs. Check whether session state survives requests going to different instances.

#### Processors

Measure response times under representative load before changing CPU allocations.

#### RAM

Allow for the Java heap, native memory and startup overhead. Check actual peak usage against the container limit.

#### SSD space

Account for the image, logs and any application data. Check the host's persistence policy before relying on local files.

## Deploy on other hosters

On another container platform, use the same image, check the port mapping and confirm the public URL from a Mosaik client.
