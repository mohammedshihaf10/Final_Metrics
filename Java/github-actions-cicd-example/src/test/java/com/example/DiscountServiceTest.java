package com.example;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class DiscountServiceTest {
    private final DiscountService discountService = new DiscountService();

    @Test
    void finalPriceAppliesDiscountCaps() {
        assertEquals(170.0, discountService.finalPrice(200.0, true, true));
    }

    @Test
    void lowAmountKeepsPriceWhenNoFlagsAreSet() {
        assertEquals(80.0, discountService.finalPrice(80.0, false, false));
    }
}
