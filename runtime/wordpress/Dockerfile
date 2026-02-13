FROM wordpress:6.4-php8.1-apache

# Install system dependencies if needed
# RUN apt-get update && apt-get install -y ...

# Copy MU Plugins (Lockdown)
COPY mu-plugins/ /var/www/html/wp-content/mu-plugins/

# Copy Themes (if any)
# COPY themes/ /var/www/html/wp-content/themes/

# Copy Snapshots / Content (This will be complex in real implementation, 
# likely involving an import script or volume mount. 
# For now, we assume content is baked in or mounted.)

# Set permissions
RUN chown -R www-data:www-data /var/www/html

# Expose port
EXPOSE 80
