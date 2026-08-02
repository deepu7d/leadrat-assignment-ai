FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
ARG VITE_CHATBOT_URL
ENV VITE_CHATBOT_URL=$VITE_CHATBOT_URL
RUN npm run build

FROM nginx:alpine
# Copy the built assets
COPY --from=builder /app/dist /usr/share/nginx/html

# Optional: Add a simple nginx configuration if routing issues occur
# COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
