package com.example;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class CalculatorTest {
    private final Calculator calculator = new Calculator();

    @Test
    void addReturnsSum() {
        assertEquals(5, calculator.add(2, 3));
    }

    @Test
    void divideRejectsZeroDivisor() {
        assertThrows(IllegalArgumentException.class, () -> calculator.divide(10, 0));
    }

    @Test
    void classifyReturnsParityForPositiveNumbers() {
        assertEquals("even", calculator.classify(8));
        assertEquals("odd", calculator.classify(3));
    }

    @Test
    void priorityCustomerIncludesCouponPath() {
        assertTrue(calculator.isPriorityCustomer(6, true, false));
    }
}
