package com.distributoros.infrastructure.config;

import com.distributoros.application.config.AppProperties;
import com.distributoros.application.port.BlobStorage;
import com.distributoros.infrastructure.storage.AzureBlobStorage;
import com.distributoros.infrastructure.storage.LocalBlobStorage;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class StorageConfig {
    @Bean
    BlobStorage blobStorage(AppProperties props) {
        return props.blob().isAzure() ? new AzureBlobStorage(props.blob()) : new LocalBlobStorage(props.blob().localDir());
    }
}
