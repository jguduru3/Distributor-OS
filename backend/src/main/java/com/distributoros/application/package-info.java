/**
 * Application layer: the use cases (take an order, reserve stock, check credit, record a payment,
 * sync to Tally) and the ports they need from the outside world ({@code application.port}).
 * Depends only on the domain. Infrastructure implements the ports; the web layer calls the use cases.
 */
package com.distributoros.application;
