/**
 * Property-Based Tests for AnalysisForm Component
 * Feature: crypto-ai-analyst, Property 1: Loading state activation on analysis trigger
 * Validates: Requirements 1.4
 */
import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import AnalysisForm from './AnalysisForm.vue'

describe('AnalysisForm', () => {
  it('should emit analyze event when button is clicked', async () => {
    const wrapper = mount(AnalysisForm, {
      props: {
        loading: false
      }
    })

    // Find and click the analyze button
    const button = wrapper.find('button')
    await button.trigger('click')

    // Check that analyze event was emitted
    expect(wrapper.emitted()).toHaveProperty('analyze')
    expect(wrapper.emitted('analyze')).toHaveLength(1)
  })

  it('should disable button when loading', () => {
    const wrapper = mount(AnalysisForm, {
      props: {
        loading: true
      }
    })

    const button = wrapper.find('button')
    expect(button.attributes('disabled')).toBeDefined()
  })

  it('should have default symbol as BTC/USDT', () => {
    const wrapper = mount(AnalysisForm)
    expect(wrapper.vm.form.symbol).toBe('BTC/USDT')
  })

  it('should have default interval as 1h', () => {
    const wrapper = mount(AnalysisForm)
    expect(wrapper.vm.form.interval).toBe('1h')
  })
})
