FROM node:20-alpine

WORKDIR /app

COPY package.json ./

# Install packages
RUN npm install

# Copy source
COPY . .

# Build step is optional for development/prototype, but next.js compile check is helpful
# We'll run dev server by default to make the container responsive to instant changes
EXPOSE 3000

CMD ["npm", "run", "dev"]
