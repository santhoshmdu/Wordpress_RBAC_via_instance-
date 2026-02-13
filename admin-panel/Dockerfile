FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

# Expose the port Vite runs on
EXPOSE 5173

# Run in dev mode for this prototype
CMD ["npm", "run", "dev", "--", "--host"]
