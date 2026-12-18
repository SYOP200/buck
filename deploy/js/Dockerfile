FROM node:22-alpine
WORKDIR /app
COPY backend/js/package*.json ./
RUN npm install --omit=dev
COPY backend/js/server.js ./
USER node
EXPOSE 8080
CMD ["npm", "start"]
