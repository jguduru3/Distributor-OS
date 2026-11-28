package com.distributoros.application.port;

public interface BlobStorage {
    void put(String path, byte[] data, String contentType);
    byte[] get(String path);
}
