import request from '@/utils/request'

export function getEmploymentAgentOverview() {
  return request({
    url: '/admin/employment-agent/overview',
    method: 'get'
  })
}
