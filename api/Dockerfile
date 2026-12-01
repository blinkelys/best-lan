FROM node:20-alpine AS builder

WORKDIR /app

COPY package*.json ./

# Install ALL deps (including dev for tsc)
RUN npm install

COPY . .
RUN npm run build

FROM node:20-alpine

WORKDIR /app

COPY --from=builder /app/package*.json ./

# Only production deps in runtime image
RUN npm install --only=production

COPY --from=builder /app/dist ./dist

EXPOSE 5000

CMD ["node", "dist/app.js"]