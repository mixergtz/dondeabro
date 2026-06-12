import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'

vi.mock('maplibre-gl', () => ({
  default: {
    Map: vi.fn().mockImplementation(() => ({
      remove: vi.fn(),
    })),
  },
}))

import MapView from '../components/MapView.vue'

describe('MapView', () => {
  it('renders the map container div', () => {
    const wrapper = mount(MapView)
    expect(wrapper.find('.map-container').exists()).toBe(true)
  })
})
