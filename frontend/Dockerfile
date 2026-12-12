# syntax=docker/dockerfile:1

# Use the official Nginx image from Docker Hub
# Alpine variant is lightweight (~23MB) 
# The nginx team publishes a variant that runs as a normal user and listens on 8080 instead of 80:

FROM nginxinc/nginx-unprivileged:alpine

# Copy our custom configuration
COPY default.conf /etc/nginx/conf.d/default.conf
COPY public/ /usr/share/nginx/html/


ARG APP_VERSION=dev
USER root
RUN echo "$APP_VERSION" > /usr/share/nginx/html/version.txt
USER 101

# Expose port 8080 for web traffic // exposed for readeability, docker is exposing ports
EXPOSE 8080